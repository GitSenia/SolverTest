from src.services.Radio_solv import solv_checkbox
from bs4 import BeautifulSoup
import logging

logging.basicConfig(
    level=logging.DEBUG, # Уровень: DEBUG (все), INFO (события), WARNING (ошибки)
    format='%(asctime)s - %(levelname)s - %(message)s' # Красивый формат вывода
)

text : str

with open("chek_box.html","r",encoding='utf-8') as f:
    text=f.read()

soup = BeautifulSoup(text, 'lxml')

answer = solv_checkbox(soup)
print(answer)