"""Разбор сохранённых курсов и пересчёт валют (без HTTP и без CLI)."""

from storage import FAVORITE_CURRENCIES


def _conversion_rates_from_block(block: dict) -> dict | None:
    """Таблица курсов из ответа API: приоритет conversion_rates, иначе rates."""
    cr = block.get("conversion_rates")
    if isinstance(cr, dict):
        return cr
    r = block.get("rates")
    if isinstance(r, dict):
        return r
    return None


def get_conversion_rates(data: dict) -> dict:
    """Одна общая таблица курсов (по первой подходящей базе в файле)."""
    for base in FAVORITE_CURRENCIES:
        block = data.get(base)
        if isinstance(block, dict):
            cr = _conversion_rates_from_block(block)
            if cr is not None:
                return cr
    for block in data.values():
        if isinstance(block, dict):
            cr = _conversion_rates_from_block(block)
            if cr is not None:
                return cr
    return {}


def get_currency_codes(data: dict) -> list[str]:
    rates = get_conversion_rates(data)
    return sorted(rates.keys())


def get_valid_currency_codes(data: dict) -> set[str]:
    """Множество допустимых кодов валют (ключи conversion_rates / rates)."""
    return set(get_conversion_rates(data).keys())


def invalid_currency_code_message(code: str) -> str:
    return (
        f'Код валюты «{code}» отсутствует в списке доступных кодов (conversion_rates).'
    )


def validate_currency_code(code: str, valid_codes: set[str]) -> None:
    if code not in valid_codes:
        raise ValueError(invalid_currency_code_message(code))


def units_of_b_per_one_a(code_a: str, code_b: str, rates: dict) -> float:
    """Сколько единиц валюты code_b за 1 единицу валюты code_a (общая база в rates)."""
    code_a = code_a.upper().strip()
    code_b = code_b.upper().strip()
    r_a = rates.get(code_a)
    r_b = rates.get(code_b)
    if r_a is None:
        raise ValueError(f"Нет курса для «{code_a}».")
    if r_b is None:
        raise ValueError(f"Нет курса для «{code_b}».")
    if r_a == 0:
        raise ValueError("Некорректный курс в таблице.")
    return r_b / r_a


INFO_REFERENCE_CURRENCIES = ("USD", "EUR", "GBP")


def convert_amount(amount: float, from_code: str, to_code: str, data: dict) -> float:
    from_code = from_code.upper().strip()
    to_code = to_code.upper().strip()
    rates = get_conversion_rates(data)
    valid = get_valid_currency_codes(data)
    validate_currency_code(from_code, valid)
    validate_currency_code(to_code, valid)
    r_from = rates[from_code]
    r_to = rates[to_code]
    if r_from == 0:
        raise ValueError("Некорректный курс для исходной валюты.")
    return amount * (r_to / r_from)


def last_update_str(data: dict) -> str:
    for base in FAVORITE_CURRENCIES:
        block = data.get(base)
        if isinstance(block, dict) and block.get("time_last_update_utc"):
            return str(block["time_last_update_utc"])
    return "не указано"
