"""Интерактивное меню конвертера валют в консоли."""

from storage import load_rates_data, update_currency_rates
from rates import (
    INFO_REFERENCE_CURRENCIES,
    convert_amount,
    get_conversion_rates,
    get_currency_codes,
    get_valid_currency_codes,
    invalid_currency_code_message,
    last_update_str,
    units_of_b_per_one_a,
    validate_currency_code,
)


def _load_rates_safe() -> dict | None:
    """Загружает курсы; при ошибке файла/сети/данных печатает сообщение без стектрейса."""
    try:
        return load_rates_data()
    except OSError as e:
        print(f"Не удалось получить курсы: {e}")
        return None
    except ValueError as e:
        print(f"Ошибка данных в файле курсов: {e}")
        return None


def _prompt_convert() -> None:
    data = _load_rates_safe()
    if data is None:
        return
    valid_codes = get_valid_currency_codes(data)
    if not valid_codes:
        print("В файле нет таблицы курсов.")
        return

    raw_amount = input("Введите сумму: ").strip().replace(",", ".")
    try:
        amount = float(raw_amount)
    except ValueError:
        print("Нужно ввести число.")
        return
    from_c = input("Код валюты, из которой конвертируем (например USD): ").strip().upper()
    to_c = input("Код валюты, в которую конвертируем (например RUB): ").strip().upper()
    if not from_c or not to_c:
        print("Нужно указать оба кода валюты.")
        return

    errors: list[str] = []
    if from_c not in valid_codes:
        errors.append(invalid_currency_code_message(from_c))
    if to_c not in valid_codes and to_c != from_c:
        errors.append(invalid_currency_code_message(to_c))
    if errors:
        for msg in errors:
            print(msg)
        return

    try:
        result = convert_amount(amount, from_c, to_c, data)
    except ValueError as e:
        print(e)
        return

    print(f"Результат: {amount} {from_c} = {result:.6g} {to_c}")
    print(f"Курс: 1 {from_c} = {result / amount:.6g} {to_c}" if amount != 0 else "")


def _show_currencies() -> None:
    data = _load_rates_safe()
    if data is None:
        return
    codes = get_currency_codes(data)
    if not codes:
        print("Список валют пуст.")
        return
    print("Доступные коды валют:")
    line: list[str] = []
    for i, c in enumerate(codes):
        line.append(c)
        if len(line) >= 12 or i == len(codes) - 1:
            print("  " + "  ".join(line))
            line = []
    print(f"Всего: {len(codes)}. Обновление курсов: {last_update_str(data)}")


def _wait_enter() -> None:
    input("Нажмите Enter для продолжения...")


def _prompt_currency_info() -> None:
    data = _load_rates_safe()
    if data is None:
        return

    rates = get_conversion_rates(data)
    valid_codes = get_valid_currency_codes(data)
    if not rates or not valid_codes:
        print("В файле нет таблицы курсов.")
        return

    codes = sorted(valid_codes)
    print("Доступные валюты:")
    line: list[str] = []
    for i, c in enumerate(codes):
        line.append(c)
        if len(line) >= 12 or i == len(codes) - 1:
            print("  " + "  ".join(line))
            line = []

    raw = input("Введите код валюты для получения информации: ").strip().upper()
    if not raw:
        print("Код не введён.")
        _wait_enter()
        return
    try:
        validate_currency_code(raw, valid_codes)
    except ValueError as e:
        print(e)
        _wait_enter()
        return

    print(f"Информация о валюте {raw}:")
    for ref in INFO_REFERENCE_CURRENCIES:
        if ref not in rates:
            continue
        try:
            u = units_of_b_per_one_a(ref, raw, rates)
        except ValueError:
            continue
        print(f"1 {ref} = {u:.6f} {raw}")
    print(f"1 {raw} = 1.000000 {raw}")
    _wait_enter()


def main() -> None:
    while True:
        print()
        print("=== Конвертер валют ===")
        print("1. Конвертировать сумму")
        print("2. Показать доступные валюты")
        print("3. Информация о конкретной валюте")
        print("4. Обновить курсы валют")
        print("5. Выход")
        choice = input("Выберите действие (1-5): ").strip()

        if choice == "1":
            _prompt_convert()
        elif choice == "2":
            _show_currencies()
        elif choice == "3":
            _prompt_currency_info()
        elif choice == "4":
            try:
                update_currency_rates()
            except OSError as e:
                print(f"Не удалось сохранить курсы: {e}")
        elif choice == "5":
            print("До свидания!")
            break
        else:
            print("Неверный выбор. Введите число от 1 до 5.")


if __name__ == "__main__":
    main()
