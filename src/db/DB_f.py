import asyncpg
from src.bot_tg import config as c


async def insert_user(user_name: str, password: str, tg_id: int, tg_name: str) -> bool:
    conn = await asyncpg.connect(host=c.HOST,user=c.USER,password=c.PASSWORD,database=c.DATABASE,port=c.PORT)
    try:
        await conn.execute(
            "INSERT INTO users (username, password_user, id_tg, tg_name) "
            "VALUES ($1, $2, $3, $4);",user_name, password, tg_id, tg_name)
        return True
    except asyncpg.exceptions.UniqueViolationError:
        return False  # пользователь с таким id_tg уже существует
    finally:
        await conn.close()


async def user_info(id_tg:int):
    conn = await asyncpg.connect(host=c.HOST, user=c.USER, password=c.PASSWORD, database=c.DATABASE ,port=c.PORT)
    row= await conn.fetchrow("Select username,password_user,tg_name from users where id_tg=$1 and payment is TRUE",id_tg)
    await conn.close()
    return row

async def update_info(username: str) -> bool:
    conn = await asyncpg.connect(host=c.HOST,user=c.USER,password=c.PASSWORD,database=c.DATABASE,port=c.PORT)
    result = await conn.execute("UPDATE users SET payment = TRUE WHERE username = $1;", username)
    await conn.close()
    updated_rows = int(result.split()[-1])
    return updated_rows > 0


def _nick(tg_name: str) -> str:
    return tg_name.strip().lstrip("@")


async def update_payment_by_nick(tg_name: str) -> bool:
    conn = await asyncpg.connect(host=c.HOST,user=c.USER,password=c.PASSWORD,database=c.DATABASE,port=c.PORT)
    result = await conn.execute(
        "UPDATE users SET payment = TRUE WHERE lower(tg_name) = lower($1);",
        _nick(tg_name),
    )
    await conn.close()
    updated_rows = int(result.split()[-1])
    return updated_rows > 0


async def delete_user_by_login(username: str) -> bool:
    conn = await asyncpg.connect(host=c.HOST,user=c.USER,password=c.PASSWORD,database=c.DATABASE,port=c.PORT)
    result = await conn.execute(
        "DELETE FROM users WHERE username = $1;",
        username.strip(),
    )
    await conn.close()
    deleted_rows = int(result.split()[-1])
    return deleted_rows > 0


async def delete_user_by_nick(tg_name: str) -> bool:
    conn = await asyncpg.connect(host=c.HOST,user=c.USER,password=c.PASSWORD,database=c.DATABASE,port=c.PORT)
    result = await conn.execute(
        "DELETE FROM users WHERE lower(tg_name) = lower($1);",
        _nick(tg_name),
    )
    await conn.close()
    deleted_rows = int(result.split()[-1])
    return deleted_rows > 0


async def list_users():
    conn = await asyncpg.connect(host=c.HOST,user=c.USER,password=c.PASSWORD,database=c.DATABASE,port=c.PORT)
    rows = await conn.fetch(
        "SELECT tg_name, username, password_user FROM users ORDER BY id;"
    )
    await conn.close()
    return rows



# async def main():
#     info = await user_info(1243262357)
#     print(info[0])
#
# import asyncio
# asyncio.run(main())