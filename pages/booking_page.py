import allure
from playwright.sync_api import Page, expect


class BookingPage:

    SUCCESS_TITLE = "Бронирование создано."
    FORM_ERROR = "Проверьте, пожалуйста, заполнение формы."

    def __init__(self, page: Page):
        self.page = page

    @allure.step("Выбрать переговорную")
    def select_room(self, room: str):
        with allure.step(f"Выбрали переговорную: {room}"):
            self.get_room_select().select_option(label=room)

    @allure.step("Указать дату")
    def fill_date(self, date: str):
        with allure.step(f"Ввели дату: {date}"):
            self.get_date_input().fill(date)

    @allure.step("Указать время")
    def fill_time(self, start: str, end: str):
        with allure.step(f"Ввели время: {start}–{end}"):
            self.get_start_time_input().fill(start)
            self.get_end_time_input().fill(end)

    @allure.step("Указать количество участников")
    def fill_participants(self, count: str):
        with allure.step(f"Ввели участников: {count}"):
            self.get_participants_input().fill(count)

    @allure.step("Указать контакты")
    def fill_contacts(self, name: str, email: str):
        with allure.step(f"Ввели имя: {name}, почту: {email}"):
            self.get_name_input().fill(name)
            self.get_email_input().fill(email)

    @allure.step("Нажать «Забронировать»")
    def click_submit(self):
        self.get_submit_button().click()

    def get_room_select(self):
        return self.page.get_by_label("Переговорная")

    def get_date_input(self):
        return self.page.get_by_label("Дата")

    def get_start_time_input(self):
        return self.page.get_by_label("Начало")

    def get_end_time_input(self):
        return self.page.get_by_label("Окончание")

    def get_participants_input(self):
        return self.page.get_by_label("Участники")

    def get_name_input(self):
        return self.page.get_by_label("Ваше имя")

    def get_email_input(self):
        return self.page.get_by_label("Рабочая почта")

    def get_submit_button(self):
        return self.page.get_by_role("button", name="Забронировать")

    def get_status(self):
        return self.page.locator("#form-status")

    def get_field_error(self, field_name: str):
        return self.page.locator(f'[data-error-for="{field_name}"]')

    def get_fields_with_error(self):
        return self.page.locator(".field.has-error")

    @allure.step("Проверить: бронирование создано")
    def check_booking_created(self, summary: str):
        with allure.step(f"Сообщение: {summary}"):
            expect(self.get_status()).to_have_class("form-status success")
            expect(self.get_status()).to_contain_text(self.SUCCESS_TITLE)
            expect(self.get_status()).to_contain_text(summary)

    @allure.step("Проверить: бронирование не создано")
    def check_booking_rejected(self, timeout: float = 2000):
        expect(self.get_status()).not_to_contain_text(self.SUCCESS_TITLE, timeout=timeout)
        expect(self.get_status()).to_have_text(self.FORM_ERROR, timeout=timeout)

    @allure.step("Проверить ошибку у поля")
    def check_field_error(self, field_name: str, text: str = "", timeout: float = 2000):
        with allure.step(f"Поле {field_name}: {text or 'есть ошибка'}"):
            if text:
                expect(self.get_field_error(field_name)).to_contain_text(text, timeout=timeout)
            else:
                expect(self.get_field_error(field_name)).not_to_be_empty(timeout=timeout)

    @allure.step("Проверить количество полей с ошибкой")
    def check_fields_with_error_count(self, count: int):
        with allure.step(f"Полей с ошибкой: {count}"):
            expect(self.get_fields_with_error()).to_have_count(count)
