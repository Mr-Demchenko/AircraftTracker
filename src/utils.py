"""Фильтрация и сортировка самолётов без привязки к API и хранилищу."""

from __future__ import annotations

from collections.abc import Iterable

from src.models import Aircraft


def filter_by_registration_country(
    aircraft: Iterable[Aircraft], countries: Iterable[str]
) -> list[Aircraft]:
    normalized = {country.strip().casefold() for country in countries if country.strip()}
    return [item for item in aircraft if item.origin_country.casefold() in normalized]


def filter_by_altitude(
    aircraft: Iterable[Aircraft], minimum: float = 0, maximum: float = float("inf")
) -> list[Aircraft]:
    if minimum < 0 or maximum < minimum:
        raise ValueError("Некорректный диапазон высот")
    return [item for item in aircraft if minimum <= item.altitude <= maximum]


def sort_by_altitude(aircraft: Iterable[Aircraft], descending: bool = True) -> list[Aircraft]:
    return sorted(aircraft, key=lambda item: item.altitude, reverse=descending)


def get_top_aircraft(aircraft: Iterable[Aircraft], count: int) -> list[Aircraft]:
    if count < 1:
        raise ValueError("Количество самолётов должно быть положительным")
    return sort_by_altitude(aircraft)[:count]
