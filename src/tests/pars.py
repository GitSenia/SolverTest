import logging

from requests import Session
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import os

from src.bot_tg import config as c
from src.services.servises import type_of_batton
from src.services.url_create import get_attempt


load_dotenv()


def _response_form(soup):
    form = soup.find("form", id="responseform")
    if form:
        return form
    return soup.find("form", action=lambda action: action and "processattempt.php" in action)


def _apply_answer(question, correct_answers, post_data):
    """Заполняет только поля одного задания. sequencecheck отправляется всегда."""
    for input_tag in question.find_all("input"):
        name = input_tag.get("name")
        if not name:
            continue

        inp_type = input_tag.get("type")

        if name.endswith("_:sequencecheck"):
            post_data[name] = input_tag.get("value", "")
            continue

        if correct_answers is None:
            continue

        if inp_type == "radio" and name.endswith("_answer"):
            value = correct_answers[0] if isinstance(correct_answers, list) else correct_answers
            post_data[name] = str(value)

        elif "_choice" in name:
            index = int(name.split("choice")[-1])
            post_data[name] = 1 if isinstance(correct_answers, list) and index in correct_answers else 0

        elif inp_type == "text":
            post_data[name] = correct_answers


def submit_test(id:int, user_name:str, password:str):
    """Проходит тест и возвращает (решено, всего) по всем страницам."""
    session = Session()
    session.post(c.url_login, data={'username': user_name, 'password': password}, allow_redirects=True)
    url_d = get_attempt(session, id)
    page = int(url_d.get("page") or 0)
    visited = set()
    solved = 0
    total = 0

    while page not in visited:
        visited.add(page)
        response = session.get(
            f"https://lms.bsuir.by/mod/quiz/attempt.php?attempt={url_d.get('attempt_id')}&cmid={id}&page={page}"
        )
        soup = BeautifulSoup(response.text, "lxml")
        form = _response_form(soup)
        if form is None:
            logging.error(f"[Страница {page}] Форма ответа не найдена")
            break

        questions = form.find_all("div", class_="que")
        if not questions:
            logging.error(f"[Страница {page}] Задания не найдены")
            break

        logging.debug(f"[Страница {page}] Заданий на странице: {len(questions)}")
        post_data = {}

        for question in questions:
            total += 1
            number = question.select_one("span.qno")
            label = number.get_text(strip=True) if number else "?"
            try:
                correct_answers = type_of_batton(question)
            except Exception as error:
                logging.debug(f"[Страница {page}] Вопрос {label} пропущен: {error}")
                correct_answers = None
            if correct_answers is None or correct_answers == "" or correct_answers == []:
                logging.debug(f"[Страница {page}] Вопрос {label}: не решён, переходим к следующему")
                correct_answers = None
            else:
                solved += 1
                logging.debug(f"[Страница {page}] Вопрос {label}: ответ {correct_answers}")
            _apply_answer(question, correct_answers, post_data)

        for field in ["attempt", "sesskey", "thispage", "nextpage", "slots"]:
            tag = form.find("input", {"name": field})
            if tag:
                post_data[field] = tag.get("value", "")

        post_data["timeup"] = 0
        post_data["mdlscrollto"] = ""

        next_input = form.find("input", {"name": "next"})
        if next_input:
            post_data["next"] = next_input.get("value") or "Следующая страница"
        else:
            next_btn = form.find("button", {"name": "next"})
            if next_btn:
                post_data["next"] = next_btn.get("value") or next_btn.get_text(strip=True) or "Следующая страница"
            else:
                post_data["next"] = "Следующая страница"

        try:
            nextpage = int(post_data.get("nextpage", -1))
        except (TypeError, ValueError):
            nextpage = -1

        response_post = session.post(form.get("action"), data=post_data)
        logging.debug(
            f"Страница {page} отправлена, заданий: {len(questions)}, статус: {response_post.status_code}"
        )

        if nextpage < 0:
            break
        page = nextpage

    logging.info(f"Решено {solved}/{total} заданий")
    return solved, total



if __name__ == "__main__":
    submit_test(c.id_APEC,os.getenv("STUDENT_NUMBER"),os.getenv("PASSWORD"))
