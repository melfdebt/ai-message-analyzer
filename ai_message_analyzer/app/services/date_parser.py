
import re
from datetime import datetime
from zoneinfo import ZoneInfo

import dateparser


def parse_deadline(
    deadline_text: str | None,
    timezone: str = "Europe/Moscow"
) -> tuple[datetime | None, str]:

    if not deadline_text or not deadline_text.strip():
        return None, "missing"

    try:
        user_timezone = ZoneInfo(timezone)
    except Exception:
        user_timezone = ZoneInfo("Europe/Moscow")

    now = datetime.now(user_timezone)

    normalized_text = re.sub(
        r"^\s*(до|к|не позднее|не позже)\s+",
        "",
        deadline_text.strip().lower()
    )

    settings = {
        "PREFER_DATES_FROM": "future",
        "RELATIVE_BASE": now,
        "TIMEZONE": timezone,
        "RETURN_AS_TIMEZONE_AWARE": True,
        "PREFER_DAY_OF_MONTH": "first"
    }

    parsed_date = dateparser.parse(
        normalized_text,
        languages=["ru", "en"],
        settings=settings
    )

    if parsed_date is None:
        return None, "ambiguous"

    if parsed_date.tzinfo is None:
        parsed_date = parsed_date.replace(tzinfo=user_timezone)

    # Проверяем, указал ли пользователь конкретное время.
    has_explicit_time = bool(
        re.search(
            r"\b\d{1,2}[:.]\d{2}\b|\bв\s+\d{1,2}\s*(?:час(?:а|ов)?|утра|вечера|дня)\b",
            normalized_text
        )
    )

    # Если время не указано, назначаем 09:00.
    if not has_explicit_time:
        parsed_date = parsed_date.replace(
            hour=9,
            minute=0,
            second=0,
            microsecond=0
        )

    if parsed_date.date() < now.date():
        return parsed_date, "past"

    return parsed_date, "parsed"
