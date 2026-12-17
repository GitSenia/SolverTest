import logging

from bs4 import BeautifulSoup
from src.services.Radio_solv import solv_radio
from src.services.Radio_solv import solv_checkbox
from src.services.Radio_solv import solv_text

def type_of_batton(question:BeautifulSoup):
    """Тип одного задания. question — блок div.que или страница с одним заданием."""
    answer = question.find("div", class_="answer") or question
    inputs = answer.find_all("input")
    typed = [(inp.get("type"), inp.get("name") or "") for inp in inputs]

    if any(inp_type == "checkbox" and "_choice" in name for inp_type, name in typed):
        return solv_checkbox(question)
    if any(inp_type == "radio" and name.endswith("_answer") for inp_type, name in typed):
        return solv_radio(question)
    if any(inp_type == "text" for inp_type, _name in typed):
        return solv_text(question)

    logging.debug("данный тип вопросов не поддержтвается")
    return None


