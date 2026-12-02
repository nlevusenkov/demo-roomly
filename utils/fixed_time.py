"""Зафиксированное «сейчас» для браузера в тестах.

Правила формы зависят от текущих даты и времени браузера (минимальная дата,
запрет прошедшего времени). Часы и часовой пояс фиксируются, чтобы результат
не зависел от момента и места запуска (в Docker — UTC).
Москва без перехода на летнее время — фиксированного смещения достаточно.
"""

from datetime import datetime, timedelta, timezone

TIMEZONE_ID = "Europe/Moscow"
MSK = timezone(timedelta(hours=3))
NOW = datetime(2030, 3, 15, 12, 0, tzinfo=MSK)
TODAY = NOW.date().isoformat()                          # 2030-03-15
TOMORROW = (NOW + timedelta(days=1)).date().isoformat()  # 2030-03-16
