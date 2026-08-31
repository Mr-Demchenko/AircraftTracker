"""Консольный интерфейс приложения."""

from __future__ import annotations

from dotenv import load_dotenv

from src.api import AircraftAPI, APIError
from src.models import Aircraft
from src.storage import JSONSaver
from src.utils import filter_by_registration_country, get_top_aircraft


def print_aircraft(items: list[Aircraft]) -> None:
    """Вывести список самолётов в консоль."""
    if not items:
        print("Самолёты не найдены.")
        return
    for index, item in enumerate(items, start=1):
        status = "на земле" if item.on_ground else "в воздухе"
        print(
            f"{index}. {item.callsign} | {item.origin_country} | "
            f"{item.altitude:.0f} м | {item.velocity:.1f} м/с | {status}"
        )


def user_interaction(
    api: AircraftAPI | None = None, saver: JSONSaver | None = None
) -> None:
    """Запустить пользовательский сценарий поиска и сохранения самолётов."""
    load_dotenv()
    service = api or AircraftAPI()
    storage = saver or JSONSaver()
    country = input("Введите название страны: ").strip()
    try:
        aircraft = service.get_aircraft(country)
    except (APIError, ValueError) as error:
        print(f"Не удалось получить данные: {error}")
        return

    added = storage.add_many(aircraft)
    print(f"Получено самолётов: {len(aircraft)}. Добавлено в JSON: {added}.")

    try:
        top_count = int(input("Введите количество самолётов для топа по высоте: "))
        print_aircraft(get_top_aircraft(aircraft, top_count))
    except ValueError as error:
        print(f"Некорректное количество: {error}")

    countries = input("Страны регистрации через запятую: ").split(",")
    print_aircraft(filter_by_registration_country(aircraft, countries))


if __name__ == "__main__":
    user_interaction()
