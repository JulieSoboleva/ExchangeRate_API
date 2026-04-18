"""Чтение и запись файла курсов, проверка «свежести», загрузка с API."""

import json
import os
import time

import api_client

FAVORITE_CURRENCIES = ["USD", "EUR", "RUB", "CNY"]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RATES_PATH = os.path.join(BASE_DIR, "currency_rates.json")
RATES_MAX_AGE_SECONDS = 24 * 60 * 60


def read_rates_file(path: str | None = None) -> dict:
    path = path or RATES_PATH
    with open(path, "r", encoding="utf-8") as file:
        try:
            return json.load(file)
        except json.JSONDecodeError as e:
            raise ValueError(
                f"Файл курсов повреждён или не в формате JSON: {e}"
            ) from e


def save_rates_file(data: dict, path: str | None = None) -> None:
    path = path or RATES_PATH
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)
    print(f"Данные сохранены в файл {os.path.basename(path)}")


def rates_file_is_fresh(path: str, max_age_seconds: float = RATES_MAX_AGE_SECONDS) -> bool:
    if not os.path.isfile(path):
        return False
    return (time.time() - os.path.getmtime(path)) < max_age_seconds


def update_currency_rates() -> None:
    all_data: dict = {}
    for currency in FAVORITE_CURRENCIES:
        rate = api_client.fetch_latest_rates(currency)
        if rate is None:
            print(f"Пропуск базы {currency} из-за ошибки запроса.")
            continue
        all_data[currency] = rate
    if not all_data:
        print("Не удалось получить ни одного курса.")
        return
    save_rates_file(all_data)


def load_rates_data(path: str | None = None) -> dict:
    """Читает курсы из файла, если он есть и не старше 24 ч; иначе запрашивает API и сохраняет."""
    path = path or RATES_PATH
    if rates_file_is_fresh(path):
        return read_rates_file(path)
    print("Файл курсов отсутствует или старше 24 часов. Загрузка с API...")
    update_currency_rates()
    if not os.path.isfile(path):
        raise FileNotFoundError(
            "Курсы не получены: запрос к API не удался, а локального файла курсов ещё нет. "
            "Проверьте подключение к интернету и повторите попытку."
        )
    return read_rates_file(path)
