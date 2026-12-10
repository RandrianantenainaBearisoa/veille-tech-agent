import random
import string
from datetime import datetime
from zoneinfo import ZoneInfo


def get_now_datetime() -> datetime | None:
    utc_tz = ZoneInfo("UTC")
    return datetime.now(utc_tz)


def get_now_datetime_utc_3() -> datetime | None:
    utc_tz = ZoneInfo("Indian/Antananarivo")
    return datetime.now(utc_tz)


def generate_random_str(length: int = 12) -> str:
    alphabet = string.ascii_letters + string.digits
    random_string = "".join(random.choices(alphabet, k=length))
    return random_string


def get_random_int_list(min: int, max: int, list_len: int):
    return [random.randint(min, max) for _ in range(list_len)]
