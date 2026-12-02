import allure
import pytest
from allure_commons.types import Severity

from pages.booking_page import BookingPage
from utils.fixed_time import TODAY, TOMORROW


@allure.tag("web")
@allure.severity(Severity.CRITICAL)
@allure.label("owner", "nlevusenkov")
@allure.feature("Бронирование переговорной")
@allure.story("Позитивные сценарии")
@allure.title("Бронирование с корректными данными создаётся")
def test_successful_booking(booking_page: BookingPage):
    booking_page.select_room("Средняя · до 10 человек")
    booking_page.fill_date(TOMORROW)
    booking_page.fill_time("10:00", "11:30")
    booking_page.fill_participants("6")
    booking_page.fill_contacts("Тест Тест", "test@test.ru")
    booking_page.click_submit()
    booking_page.check_booking_created(f"Средняя, {TOMORROW}, 10:00–11:30 · Тест Тест")
    booking_page.check_fields_with_error_count(0)


@allure.tag("web")
@allure.severity(Severity.CRITICAL)
@allure.label("owner", "nlevusenkov")
@allure.feature("Бронирование переговорной")
@allure.story("Негативные сценарии")
@allure.title("Участников больше вместимости «Малой» — бронь отклоняется")
def test_invalid_booking(booking_page: BookingPage):
    booking_page.select_room("Малая · до 4 человек")
    booking_page.fill_date(TOMORROW)
    booking_page.fill_time("10:00", "11:00")
    booking_page.fill_participants("5")
    booking_page.fill_contacts("Тест Тест", "test@test.ru")
    booking_page.click_submit()
    booking_page.check_booking_rejected()
    booking_page.check_field_error("participants", "максимум 4")
    # Остальные поля заполнены верно — ошибка только у «Участники»
    booking_page.check_fields_with_error_count(1)


@pytest.mark.xfail(
    strict=True,
    reason="BUG-01: на текущую дату принимается время начала, которое уже прошло",
    raises=AssertionError,
)
@allure.tag("web")
@allure.severity(Severity.CRITICAL)
@allure.label("owner", "nlevusenkov")
@allure.feature("Бронирование переговорной")
@allure.story("Дефекты")
@allure.title("BUG-01: бронь на прошедшее время сегодня должна отклоняться")
def test_discovered_defect(booking_page: BookingPage):
    booking_page.select_room("Средняя · до 10 человек")
    booking_page.fill_date(TODAY)
    booking_page.fill_time("09:00", "10:00")
    booking_page.fill_participants("5")
    booking_page.fill_contacts("Тест Тест", "test@test.ru")
    booking_page.click_submit()
    booking_page.check_booking_rejected()
    booking_page.check_field_error("startTime")
