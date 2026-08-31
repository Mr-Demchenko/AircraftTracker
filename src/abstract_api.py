"""Абстракции внешних API и хранилищ."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from src.models import Aircraft


class ExternalAircraftAPI(ABC):
    """Контракт сервиса геокодирования и получения самолётов."""

    @abstractmethod
    def get_country_bounds(self, country: str) -> tuple[float, float, float, float]:
        """Вернуть south, north, west, east для страны."""

    @abstractmethod
    def get_aircraft(self, country: str) -> list[Aircraft]:
        """Вернуть самолёты в прямоугольных границах страны."""


class AircraftStorage(ABC):
    """Контракт заменяемого хранилища самолётов."""

    @abstractmethod
    def add_aircraft(self, aircraft: Aircraft) -> bool:
        """Добавить самолёт, если его ещё нет."""

    @abstractmethod
    def get_aircraft(self, **criteria: Any) -> list[Aircraft]:
        """Получить самолёты, соответствующие критериям."""

    @abstractmethod
    def delete_aircraft(self, aircraft: Aircraft) -> bool:
        """Удалить самолёт."""
