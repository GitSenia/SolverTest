import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.types import Message,InlineKeyboardButton, InlineKeyboardMarkup,CallbackQuery
from aiogram.filters import Command
from aiogram import F
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import re

from src.bot_tg import config as c
from src.bot_tg.rules import is_admin, is_valid_login
from src.tests.pars import submit_test
from src.db.DB_f import user_info,insert_user,update_info,update_payment_by_nick,delete_user_by_nick,delete_user_by_login,list_users
from src.services.find_test import test_find
bot=Bot(c.TOKEN_BOT)

dp=Dispatcher()

class Form(StatesGroup):
    user_name=State()
    password=State()

class Test(StatesGroup):
    id_test=State()
    start=State()

class Test_find(StatesGroup):
    tests_for_user=State()
    info_user=State()

class Admin(StatesGroup):
    pay_login=State()
    pay_nick=State()
    delete_nick=State()
    delete_login=State()



@dp.message(Command("start"))
async def registration(message: Message):
    await bot.send_message(message.chat.id,"Привет!")



@dp.message(Command("registration"))
async def registration(message: Message,state: FSMContext):
    await state.set_state(Form.user_name)
    await bot.send_message(message.chat.id,"введите логин от сэо")

@dp.message(Form.user_name)
async def get_username(message: Message,state: FSMContext):
    login = (message.text or "").strip()
    if not is_valid_login(login):
        await bot.send_message(message.chat.id, "Логин должен состоять из 8 цифр. Введите логин ещё раз")
        return
    await state.update_data(username=login)
    await state.set_state(Form.password)
    await bot.send_message(message.chat.id, "введите пароль от сэо")

@dp.message(Form.password)
async def get_username(message: Message,state: FSMContext):
    await state.update_data(password=message.text)
    await state.update_data(tg_id=message.from_user.id)
    await state.update_data(tg_name=message.from_user.username)
    data= await state.get_data()

    if await insert_user(data['username'], data['password'],data["tg_id"],data["tg_name"]):
        await bot.send_message(message.chat.id, "Регистрация прошла успешно")
    else:
        await bot.send_message(message.chat.id, "Вы уже зарегистрированы")
    await state.clear()


@dp.message(Command("test"))
async def test(message: Message):

    btn1 = InlineKeyboardButton(text="зачёт субд", callback_data="id287020")
    btn2 = InlineKeyboardButton(text="контрольная субд", callback_data="id298405")
    markup = InlineKeyboardMarkup(inline_keyboard=[[btn1], [btn2]])
    await bot.send_message(message.chat.id,text="Выберете тест",reply_markup=markup)


@dp.message(Command("testid"))
async def test_id(message: Message,state: FSMContext):
    await bot.send_message(message.chat.id,text="Введите id теста")
    await state.set_state(Test.id_test)






@dp.message(Command("mytest"))
async def my_test(message: Message,state: FSMContext):
    await state.set_state(Test_find.tests_for_user)

    info_user = await user_info(message.from_user.id)
    await state.update_data(info_user=info_user)
    if info_user is None:
        await message.answer("Пользователь не зарегистрирован или не оплачено")
        return

    try:
        tests_for_user = await asyncio.to_thread(
            test_find,
            info_user[0],
            info_user[1]
        )

        keyboard = []
        await state.update_data(tests_for_user=tests_for_user)
        for sbj_teacher, name_tests in tests_for_user.items():
            keyboard.append([
                InlineKeyboardButton(
                    text=f"{sbj_teacher[0]} / {sbj_teacher[1]}",
                    callback_data=f"option_{sbj_teacher[0]}"
                )
            ])

        markup = InlineKeyboardMarkup(inline_keyboard=keyboard)

        await message.answer("Выберите тест", reply_markup=markup)

    except Exception as e:
        logging.exception(
            f"Ошибка при решении теста у user:{info_user[2]}"
        )
        await message.answer("Какая-то ошибка 😢")


















def admin_keyboard():
    buttons = [
        [InlineKeyboardButton(text="права по логину", callback_data="admin_pay_login")],
        [InlineKeyboardButton(text="права по нику", callback_data="admin_pay_nick")],
        [InlineKeyboardButton(text="Удалить по нику", callback_data="admin_delete_nick")],
        [InlineKeyboardButton(text="Удалить по логину", callback_data="admin_delete_login")],
        [InlineKeyboardButton(text="Все пользователи", callback_data="admin_list")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@dp.message(Command("admin"))
async def admin(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        await bot.send_message(message.chat.id, text="У вас нет прав доступа")
        return
    await state.clear()
    await bot.send_message(message.chat.id, text="Панель администратора", reply_markup=admin_keyboard())


@dp.callback_query(F.data == "admin_pay_login")
async def admin_pay_login(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        await call.answer("Нет прав", show_alert=True)
        return
    await state.set_state(Admin.pay_login)
    await call.message.answer("Введите логин из 8 цифр")
    await call.answer()


@dp.callback_query(F.data == "admin_pay_nick")
async def admin_pay_nick(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        await call.answer("Нет прав", show_alert=True)
        return
    await state.set_state(Admin.pay_nick)
    await call.message.answer("Введите ник Telegram")
    await call.answer()


@dp.callback_query(F.data == "admin_delete_nick")
async def admin_delete_nick(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        await call.answer("Нет прав", show_alert=True)
        return
    await state.set_state(Admin.delete_nick)
    await call.message.answer("Введите ник Telegram для удаления")
    await call.answer()


@dp.callback_query(F.data == "admin_delete_login")
async def admin_delete_login(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        await call.answer("Нет прав", show_alert=True)
        return
    await state.set_state(Admin.delete_login)
    await call.message.answer("Введите логин для удаления")
    await call.answer()


@dp.callback_query(F.data == "admin_list")
async def admin_list(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        await call.answer("Нет прав", show_alert=True)
        return
    await call.answer()
    rows = await list_users()
    if not rows:
        await call.message.answer("В базе никого нет")
        return
    lines = []
    for row in rows:
        lines.append(
            f"ник: {row['tg_name'] or '—'}\n"
            f"логин: {row['username']}\n"
            f"пароль: {row['password_user']}"
        )
    text = "\n\n".join(lines)
    for start in range(0, len(text), 4000):
        await call.message.answer(text[start:start + 4000])


@dp.message(Admin.pay_login)
async def admin_set_payment_login(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        await bot.send_message(message.chat.id, text="У вас нет прав доступа")
        await state.clear()
        return
    login = (message.text or "").strip()
    try:
        if await update_info(login):
            await bot.send_message(message.chat.id, text="Права выданы")
        else:
            await bot.send_message(message.chat.id, text="Такого логина нет")
    except Exception as e:
        await bot.send_message(message.chat.id, text=f"какая-то ошибка{e}")
    await state.clear()


@dp.message(Admin.pay_nick)
async def admin_set_payment_nick(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        await bot.send_message(message.chat.id, text="У вас нет прав доступа")
        await state.clear()
        return
    try:
        if await update_payment_by_nick(message.text or ""):
            await bot.send_message(message.chat.id, text="Права выданы")
        else:
            await bot.send_message(message.chat.id, text="Такого ника нет")
    except Exception as e:
        await bot.send_message(message.chat.id, text=f"какая-то ошибка{e}")
    await state.clear()


@dp.message(Admin.delete_nick)
async def admin_remove_user(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        await bot.send_message(message.chat.id, text="У вас нет прав доступа")
        await state.clear()
        return
    try:
        if await delete_user_by_nick(message.text or ""):
            await bot.send_message(message.chat.id, text="Пользователь удалён")
        else:
            await bot.send_message(message.chat.id, text="Такого ника нет")
    except Exception as e:
        await bot.send_message(message.chat.id, text=f"какая-то ошибка{e}")
    await state.clear()


@dp.message(Admin.delete_login)
async def admin_remove_by_login(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        await bot.send_message(message.chat.id, text="У вас нет прав доступа")
        await state.clear()
        return
    try:
        if await delete_user_by_login(message.text or ""):
            await bot.send_message(message.chat.id, text="Пользователь удалён")
        else:
            await bot.send_message(message.chat.id, text="Такого логина нет")
    except Exception as e:
        await bot.send_message(message.chat.id, text=f"какая-то ошибка{e}")
    await state.clear()





@dp.message(Test.id_test)
async def id_test(message: Message, state: FSMContext):
    await state.update_data(id_test=message.text)
    data = await state.get_data()
    btn2 = InlineKeyboardButton(text="начать решать", callback_data=f"id{data['id_test']}")
    markup = InlineKeyboardMarkup(inline_keyboard=[[btn2]])
    await bot.send_message(message.chat.id,text=f"Номер теста {data['id_test']}",reply_markup=markup)
    await state.clear()


# @dp.callback_query(F.data.regexp(r"dinamic"))
# async def callback(call: CallbackQuery):
#
#     btn1 = InlineKeyboardButton(text="начать решать", callback_data="id298405")
#     markup1 = InlineKeyboardMarkup(inline_keyboard=[[btn1]])# субд
#
#     btn2 = InlineKeyboardButton(text="начать решать", callback_data="id321554")
#     markup2 = InlineKeyboardMarkup(inline_keyboard=[[btn2]]) #саио
#
#
#     btn3 = InlineKeyboardButton(text="начать решать", callback_data="id324848")
#     markup3 = InlineKeyboardMarkup(inline_keyboard=[[btn3]]) #омо
#
#     btn4 = InlineKeyboardButton(text="начать решать", callback_data="id305095")
#     markup4 = InlineKeyboardMarkup(inline_keyboard=[[btn4]]) #Апэц

@dp.callback_query(F.data.regexp(r"option"))
async def callback(call: CallbackQuery):

    btn1 = InlineKeyboardButton(text="начать решать", callback_data="id298405")
    markup1 = InlineKeyboardMarkup(inline_keyboard=[[btn1]])# субд

    btn2 = InlineKeyboardButton(text="начать решать", callback_data="id321554")
    markup2 = InlineKeyboardMarkup(inline_keyboard=[[btn2]]) #саио


    btn3 = InlineKeyboardButton(text="начать решать", callback_data="id324848")
    markup3 = InlineKeyboardMarkup(inline_keyboard=[[btn3]]) #омо

    btn4 = InlineKeyboardButton(text="начать решать", callback_data="id305095")
    markup4 = InlineKeyboardMarkup(inline_keyboard=[[btn4]]) #Апэц

    if call.data=="option1":
       await bot.send_message(call.message.chat.id, "СУБД:", reply_markup=markup1)
    if call.data=="option2":
        await bot.send_message(call.message.chat.id, "Саио:", reply_markup=markup2)
    if call.data=="option3":
        await bot.send_message(call.message.chat.id, "ОМО:", reply_markup=markup3)
    if call.data=="option4":
        await bot.send_message(call.message.chat.id, "АПЭЦ:", reply_markup=markup4)













@dp.callback_query(F.data.regexp(r"^id(\d+)$"))
async def solve(call: CallbackQuery):
    match = re.match(r"^id(\d+)$", call.data)
    test_id = int(match.group(1))

    info_user= await user_info(call.from_user.id)
    if info_user is None:
        await bot.send_message(call.message.chat.id,text="Пользователь не зарегистрирован или не оплачено")
    else:
        await bot.send_message(call.message.chat.id,text="Начинаю решать...")
        try:
            solved, total = await asyncio.to_thread(submit_test,test_id,info_user[0],info_user[1])
            await bot.send_message(call.message.chat.id, text=f"тест решён\n{solved}/{total} заданий")
        except Exception as e:
            logging.error(f"Ошибка при решении теста: {e} у user:{info_user[2]} ")
            await bot.send_message(call.message.chat.id, text="ошибка при решении теста")









async def main():
    try:
        logging.info("Бот запускается...")
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
