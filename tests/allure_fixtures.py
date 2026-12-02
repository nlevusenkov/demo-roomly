import re
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Any

import allure
import pytest
from jinja2 import Environment, FileSystemLoader
from playwright.sync_api import ConsoleMessage, Response

TEMPLATES_PATH = Path(__file__).parent.parent / "utils"


# ── Console capture ──

CONSOLE_ERROR_EXCEPTIONS: list[str] = []


@pytest.fixture(scope="function", autouse=True)
def capture_console(page):
    console_messages = []

    def on_console(msg: ConsoleMessage):
        console_messages.append(msg)

    page.on("console", on_console)
    yield
    attach_console_message_to_allure(console_messages)
    check_console_errors(console_messages)


def check_console_errors(console_messages: list[ConsoleMessage] | None):
    if not console_messages:
        return
    for error in (msg for msg in console_messages if msg.type.lower() == "error"):
        if not any(re.search(p, error.text, re.IGNORECASE) for p in CONSOLE_ERROR_EXCEPTIONS):
            pytest.fail(f"Обнаружена критическая ошибка в консоли браузера ({error.text})")


def attach_console_message_to_allure(console_messages: list[ConsoleMessage] | None):
    if console_messages:
        allure.attach(
            render("console_report.html", logs=console_messages),
            name="console_report",
            attachment_type=allure.attachment_type.HTML,
        )


# ── Network capture ──

@dataclass
class NetworkRequest:
    url: str
    method: str
    request_body: str | None
    response_body: Any | None
    status: int
    resource_type: str


@pytest.fixture(scope="function", autouse=True)
def capture_network(page):
    responses = []

    def on_response(response: Response):
        response_body = None
        if "application/json" in response.headers.get("content-type", ""):
            try:
                response_body = response.json()
            except Exception:
                pass
        responses.append(asdict(NetworkRequest(
            url=response.request.url,
            method=response.request.method,
            request_body=response.request.post_data,
            response_body=response_body,
            status=response.status,
            resource_type=response.request.resource_type,
        )))

    page.on("response", on_response)
    yield responses
    allure.attach(
        render("network_report.html", responses=responses),
        name="network_report",
        attachment_type=allure.attachment_type.HTML,
    )


# ── Screenshot ──

@pytest.fixture(scope="function", autouse=True)
def capture_screenshot(capture_console, capture_network, page):
    yield
    allure.attach(
        page.screenshot(full_page=True),
        name="screenshot",
        attachment_type=allure.attachment_type.PNG,
    )


def render(template: str, **context) -> str:
    env = Environment(loader=FileSystemLoader(TEMPLATES_PATH))
    return env.get_template(template).render(
        generation_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"), **context
    )
