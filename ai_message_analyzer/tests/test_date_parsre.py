
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.services.date_parser import parse_deadline


def test_date_parser():
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%d.%m.%Y")

    test_cases = [
        ("завтра", "parsed"),
        ("до 30 декабря", "parsed"),
        (None, "missing"),
        ("", "missing"),
        ("непонятно когда", "ambiguous"),
    ]

    for deadline_text, expected_status in test_cases:
        result, status = parse_deadline(deadline_text)

        print(f"\nСрок: {deadline_text}")
        print(f"Результат: {result}")
        print(f"Статус: {status}")

        assert status == expected_status

    print("\nВсе тесты успешно пройдены!")


if __name__ == "__main__":
    test_date_parser()
