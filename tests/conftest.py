import pytest

from utils.fixed_time import NOW, TIMEZONE_ID

pytest_plugins = ["tests.allure_fixtures"]


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "viewport": {"width": 1920, "height": 1080},
        "timezone_id": TIMEZONE_ID,
        "locale": "ru-RU",
    }


@pytest.fixture()
def page(new_context, base_url):
    context = new_context()
    page = context.new_page()
    page.clock.set_fixed_time(NOW)
    page.goto(base_url)
    yield page


@pytest.fixture()
def booking_page(page):
    from pages.booking_page import BookingPage
    return BookingPage(page)
