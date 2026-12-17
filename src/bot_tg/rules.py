import re

ADMIN_IDS = [945376146, 5778651984]


def is_valid_login(login: str) -> bool:
    return bool(re.fullmatch(r"\d{8}", (login or "").strip()))


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS
