"""A small ADK agent with three deterministic tools.

The tools return fixed data so the golden set in tests/golden can assert
on exact tool calls and on the final answer.
"""

import os

from google.adk.agents import Agent

_WEATHER = {
    "london": {"condition": "cloudy", "temperature_c": 15},
    "new york": {"condition": "sunny", "temperature_c": 25},
    "kolkata": {"condition": "humid", "temperature_c": 32},
    "tokyo": {"condition": "rainy", "temperature_c": 18},
}

# Units of each currency per 1 USD (fixed demo rates).
_RATES_PER_USD = {"USD": 1.0, "EUR": 0.92, "GBP": 0.79, "INR": 83.0, "JPY": 150.0}


def get_weather(city: str) -> dict:
    """Returns the current weather report for a city.

    Args:
        city: Name of the city, for example "London".

    Returns:
        dict with "status" ("success" or "error") and either "report" or
        "error_message".
    """
    data = _WEATHER.get(city.strip().lower())
    if data is None:
        return {
            "status": "error",
            "error_message": f"Weather information for '{city}' is not available.",
        }
    return {
        "status": "success",
        "report": (
            f"The weather in {city.strip().title()} is {data['condition']} "
            f"with a temperature of {data['temperature_c']}°C."
        ),
    }


def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
    """Converts an amount of money from one currency to another.

    Args:
        amount: The amount to convert.
        from_currency: ISO code of the source currency, for example "USD".
        to_currency: ISO code of the target currency, for example "EUR".

    Returns:
        dict with "status" and either "converted_amount" or "error_message".
    """
    src, dst = from_currency.strip().upper(), to_currency.strip().upper()
    if src not in _RATES_PER_USD or dst not in _RATES_PER_USD:
        return {
            "status": "error",
            "error_message": (
                f"Unsupported currency. Supported: {', '.join(sorted(_RATES_PER_USD))}."
            ),
        }
    converted = round(amount / _RATES_PER_USD[src] * _RATES_PER_USD[dst], 2)
    return {
        "status": "success",
        "converted_amount": converted,
        "currency": dst,
        "report": f"{amount:g} {src} is {converted:.2f} {dst}.",
    }


def calculate_tip(bill_amount: float, tip_percent: float) -> dict:
    """Calculates the tip and the total for a restaurant bill.

    Args:
        bill_amount: The bill before tip.
        tip_percent: Tip percentage, for example 15 for 15%.

    Returns:
        dict with "status", "tip" and "total".
    """
    if bill_amount < 0 or tip_percent < 0:
        return {"status": "error", "error_message": "Amounts must not be negative."}
    tip = round(bill_amount * tip_percent / 100, 2)
    return {"status": "success", "tip": tip, "total": round(bill_amount + tip, 2)}


root_agent = Agent(
    name="simple_agent",
    model=os.getenv("AGENT_MODEL", "gemini-flash-latest"),
    description="Answers questions about weather, currency conversion and tips.",
    instruction=(
        "You are a concise helper with three tools.\n"
        "- For weather questions call get_weather with the city name exactly "
        "as the user wrote it.\n"
        "- For currency conversion call convert_currency with ISO currency "
        "codes in upper case (USD, EUR, GBP, INR, JPY).\n"
        "- For tip questions call calculate_tip with the bill amount and the "
        "tip percentage as numbers.\n"
        "When a tool returns a 'report', answer with that report sentence "
        "only. For calculate_tip answer exactly: 'The tip is $<tip> and the "
        "total is $<total>.' using two decimals. If a tool returns an error, "
        "repeat its error_message. For anything else, briefly say you can "
        "help with weather, currency conversion and tip calculation."
    ),
    tools=[get_weather, convert_currency, calculate_tip],
)
