import os

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")
API_URL = os.getenv("API_URL")
MODEL = os.getenv("MODEL")


def _chat_completions_url(api_url: str) -> str:
    url = api_url.rstrip("/")
    if url.endswith("/chat/completions"):
        return url
    return f"{url}/chat/completions"


def solve_question(question: str, answers: list[str]) -> str:
    if not API_KEY or not API_URL or not MODEL:
        raise RuntimeError("В .env нужны API_KEY, API_URL и MODEL")

    prompt = (
        "Ты решаешь тест. Дай только правильный номер ответа без объяснений.\n\n"
        f"Вопрос: {question}\n\n"
        "Варианты ответа:\n"
    )

    for i, ans in enumerate(answers, start=1):
        prompt += f"{i}. {ans}\n"

    response = requests.post(
        _chat_completions_url(API_URL),
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
            "max_tokens": 256,
        },
        timeout=60,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    return (content or "").strip()
