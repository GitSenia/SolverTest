import logging

from bs4 import BeautifulSoup
from src.services.Ai_f import solve_question,solve_question_text

def solv_radio(soup: BeautifulSoup, max_attempts=10):

    qtext_div = soup.find("div", class_="qtext")
    if not qtext_div or not qtext_div.text.strip():
        logging.debug("Вопрос содержит только изображение или текст отсутствует, пропускаем")
        return None

    question = qtext_div.text.strip()

    # ИСПРАВЛЕНО: варианты картываем правильно
    answers = [
        div.text.strip()
        for div in soup.find_all("div", class_="flex-fill")
        if div.text.strip()
    ]
    if not answers:
        answers = [
            div.text.strip()
            for div in soup.find_all("label", class_="ms-1")
            if div.text.strip()
        ]

    logging.debug(question)
    logging.debug(answers)

    if not answers:
        logging.debug("Варианты ответа не найдены, пропускаем")
        return None

    for attempt in range(1, max_attempts + 1):
        logging.debug(f"Попытка {attempt}")
        try:
            result = solve_question(question, answers)
        except Exception as error:
            logging.debug(f"Попытка {attempt} не удалась: {error}")
            continue
        logging.debug(result)
        if not result:
            continue

        if result[0].isdigit():
            num = int(result.split(".")[0]) - 1
            logging.debug(f"Выбран ответ: {num}")
            return num

    logging.debug("Не удалось определить правильный ответ")
    return None



def solv_checkbox(soup: BeautifulSoup, max_attempts=10):

    qtext_div = soup.find("div", class_="qtext")
    if not qtext_div or not qtext_div.text.strip():
        logging.debug("Вопрос содержит только изображение или текст отсутствует, пропускаем")
        return None

    question = qtext_div.text.strip()

    answers = [
        div.text.strip()
        for div in soup.find_all("div", class_="flex-fill")
        if div.text.strip()
    ]

    logging.debug(question)
    logging.debug(answers)

    if not answers:
        logging.debug("Варианты ответа не найдены, пропускаем")
        return None

    for attempt in range(1, max_attempts + 1):
        logging.debug(f"Попытка {attempt}")
        try:
            result = solve_question(question, answers)
        except Exception as error:
            logging.debug(f"Попытка {attempt} не удалась: {error}")
            continue
        if not result:
            continue

        nums = []
        parts = result.replace(",", " ").split()

        for x in parts:
            if x.isdigit():
                nums.append(int(x) - 1)

        if nums:
            logging.debug(f"Выбраны ответы: {nums}")
            return nums

    logging.debug("Не удалось определить ответы")
    return None


def solv_text(soup: BeautifulSoup, max_attempts=5):
    qtext_div = soup.find("div", class_="qtext")
    if not qtext_div or not qtext_div.text.strip():
        logging.debug("Вопрос с текстовым ответом пустой, пропускаем")
        return None

    question = qtext_div.text.strip()
    logging.debug(question)


    try:
        answer = solve_question_text(question)
    except Exception as error:
        logging.debug(f"Текстовый ответ не получен: {error}")
        return None
    logging.debug(question)
    logging.debug(answer)
    if not answer:
        return None

    return answer



#
# q = "Какие из следующих алгоритмов относятся к методам обучения с учителем?"
#
# ans = ["Метод опорных векторов",
#        "Метод главных компонент",
#        "Случайный лес",
#        "Логистическая регрессия",
#         "K-средних"
#        ]
#
# result = solve_question(q, ans)
# print("Ответ нейросети:", result)
#
# #
# #
