"""Доменная модель самолёта с валидацией и инкапсуляцией."""

from __future__ import annotations

from functools import total_ordering
from typing import Any, Iterable


@total_ordering
class Aircraft:
    """Снимок состояния самолёта из OpenSky."""

    def __init__(
        self,
        icao24: str,
        callsign: str | None,
        origin_country: str,
        velocity: float | int | None,
        altitude: float | int | None,
        latitude: float | int | None = None,
        longitude: float | int | None = None,
        on_ground: bool = False,
    ) -> None:
        self._icao24 = self._validate_icao24(icao24)
        self._callsign = (callsign or "UNKNOWN").strip() or "UNKNOWN"
        self._origin_country = self._validate_text(origin_country, "Страна регистрации")
        self._velocity = self._validate_non_negative(velocity, "Скорость")
        self._altitude = self._validate_non_negative(altitude, "Высота")
        self._latitude = self._validate_coordinate(latitude, -90, 90, "Широта")
        self._longitude = self._validate_coordinate(longitude, -180, 180, "Долгота")
        self._on_ground = bool(on_ground)

    @staticmethod
    def _validate_icao24(value: str) -> str:
        normalized = str(value).strip().lower()
        if len(normalized) != 6 or any(char not in "0123456789abcdef" for char in normalized):
            raise ValueError("ICAO24 должен состоять из шести шестнадцатеричных символов")
        return normalized

    @staticmethod
    def _validate_text(value: str, field: str) -> str:
        normalized = str(value).strip()
        if not normalized:
            raise ValueError(f"{field} не может быть пустой")
        return normalized

    @staticmethod
    def _validate_non_negative(value: float | int | None, field: str) -> float:
        number = 0.0 if value is None else float(value)
        if number < 0:
            raise ValueError(f"{field} не может быть отрицательной")
        return number

    @staticmethod
    def _validate_coordinate(
        value: float | int | None, minimum: float, maximum: float, field: str
    ) -> float | None:
        if value is None:
            return None
        number = float(value)
        if not minimum <= number <= maximum:
            raise ValueError(f"{field} должна быть в диапазоне {minimum}..{maximum}")
        return number

    @property
    def icao24(self) -> str:
        return self._icao24

    @property
    def callsign(self) -> str:
        return self._callsign

    @property
    def origin_country(self) -> str:
        return self._origin_country

    @property
    def velocity(self) -> float:
        return self._velocity

    @property
    def altitude(self) -> float:
        return self._altitude

    @property
    def latitude(self) -> float | None:
        return self._latitude

    @property
    def longitude(self) -> float | None:
        return self._longitude

    @property
    def on_ground(self) -> bool:
        return self._on_ground

    def is_higher_than(self, other: Aircraft) -> bool:
        """Сравнить самолёты по высоте."""
        if not isinstance(other, Aircraft):
            raise TypeError("Сравнение возможно только с Aircraft")
        return self.altitude > other.altitude

    def __lt__(self, other: object) -> bool:
        """Сравнить самолёты по скорости."""
        if not isinstance(other, Aircraft):
            return NotImplemented
        return self.velocity < other.velocity

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Aircraft):
            return False
        return self.icao24 == other.icao24

    def __hash__(self) -> int:
        return hash(self.icao24)

    def __repr__(self) -> str:
        return (
            f"Aircraft(callsign={self.callsign!r}, country={self.origin_country!r}, "
            f"velocity={self.velocity:.1f}, altitude={self.altitude:.1f})"
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "icao24": self.icao24,
            "callsign": self.callsign,
            "origin_country": self.origin_country,
            "velocity": self.velocity,
            "altitude": self.altitude,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "on_ground": self.on_ground,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Aircraft:
        return cls(**data)

    @classmethod
    def from_state_vector(cls, state: list[Any]) -> Aircraft:
        if len(state) < 10:
            raise ValueError("Вектор OpenSky содержит недостаточно полей")
        return cls(
            icao24=state[0],
            callsign=state[1],
            origin_country=state[2],
            longitude=state[5],
            latitude=state[6],
            altitude=state[7] if state[7] is not None else (state[13] if len(state) > 13 else None),
            on_ground=state[8],
            velocity=state[9],
        )

    @classmethod
    def cast_to_object_list(cls, states: Iterable[list[Any]]) -> list[Aircraft]:
        result: list[Aircraft] = []
        for state in states:
            try:
                result.append(cls.from_state_vector(state))
            except (ValueError, TypeError, IndexError):
                continue
        return result
