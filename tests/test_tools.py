"""Fast, deterministic asserts on the tools. No LLM calls."""

import pytest

from simple_agent.agent import calculate_tip, convert_currency, get_weather, root_agent


def test_agent_registers_all_tools():
    names = {t.__name__ for t in root_agent.tools}
    assert names == {"get_weather", "convert_currency", "calculate_tip"}


@pytest.mark.parametrize(
    "city, expected",
    [
        ("London", "The weather in London is cloudy with a temperature of 15°C."),
        ("  new york ", "The weather in New York is sunny with a temperature of 25°C."),
        ("KOLKATA", "The weather in Kolkata is humid with a temperature of 32°C."),
    ],
)
def test_get_weather_known_city(city, expected):
    result = get_weather(city)
    assert result["status"] == "success"
    assert result["report"] == expected


def test_get_weather_unknown_city():
    result = get_weather("Atlantis")
    assert result["status"] == "error"
    assert "Atlantis" in result["error_message"]


@pytest.mark.parametrize(
    "amount, src, dst, expected",
    [
        (100, "USD", "EUR", 92.0),
        (100, "usd", "inr", 8300.0),
        (79, "GBP", "USD", 100.0),
        (50, "EUR", "EUR", 50.0),
    ],
)
def test_convert_currency(amount, src, dst, expected):
    result = convert_currency(amount, src, dst)
    assert result["status"] == "success"
    assert result["converted_amount"] == pytest.approx(expected)
    assert result["currency"] == dst.upper()


def test_convert_currency_unsupported():
    result = convert_currency(10, "USD", "XYZ")
    assert result["status"] == "error"
    assert "Unsupported currency" in result["error_message"]


@pytest.mark.parametrize(
    "bill, pct, tip, total",
    [(80, 15, 12.0, 92.0), (100, 0, 0.0, 100.0), (45.5, 20, 9.1, 54.6)],
)
def test_calculate_tip(bill, pct, tip, total):
    result = calculate_tip(bill, pct)
    assert result == {"status": "success", "tip": tip, "total": total}


def test_calculate_tip_negative():
    assert calculate_tip(-1, 10)["status"] == "error"
