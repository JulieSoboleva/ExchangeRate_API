"""HTTP-клиент к exchangerate-api (open.er-api.com)."""

import requests

TIMEOUT_SECONDS = 30


def fetch_latest_rates(currency_code: str) -> dict | None:
    """
    Запрашивает JSON с курсами для базовой валюты currency_code.
    При любой ошибке сети или ответа печатает понятное сообщение и возвращает None
    (исключения наружу не пробрасывает).
    """
    url = f"https://open.er-api.com/v6/latest/{currency_code}"
    try:
        response = requests.get(url, timeout=TIMEOUT_SECONDS)
    except requests.exceptions.Timeout:
        print(
            f"Превышено время ожидания ответа сервера при запросе курса {currency_code}."
        )
        return None
    except requests.exceptions.ConnectionError:
        print(
            f"Не удалось подключиться к серверу курсов (проверьте интернет) при запросе {currency_code}."
        )
        return None
    except requests.exceptions.RequestException as e:
        print(f"Ошибка сети при запросе курса {currency_code}: {e}")
        return None

    if response.status_code != 200:
        print(f"Ошибка при получении курса валюты {currency_code}: код ответа {response.status_code}.")
        return None

    try:
        data = response.json()
    except ValueError:
        print(
            f"Сервер вернул данные, которые не удалось разобрать как JSON (курс {currency_code})."
        )
        return None
    return data
