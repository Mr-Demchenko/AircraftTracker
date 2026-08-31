"""JSON-коннектор для хранения самолётов."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.abstract_api import AircraftStorage
from src.models import Aircraft


class JSONSaver(AircraftStorage):
    """Хранилище самолётов в JSON-файле."""

    def __init__(self, path: str | Path = "data/aircraft.json") -> None:
        """Создать хранилище с указанным путём к JSON-файлу."""
        self._path = Path(path)

    def _read(self) -> list[dict[str, Any]]:
        """Прочитать записи из JSON-файла."""
        if not self._path.exists():
            return []
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise ValueError(f"Повреждён JSON-файл: {self._path}") from error
        if not isinstance(data, list):
            raise ValueError("Корень JSON-хранилища должен быть списком")
        return data

    def _write(self, records: list[dict[str, Any]]) -> None:
        """Записать записи в JSON-файл через временный файл."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self._path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        temporary.replace(self._path)

    def add_aircraft(self, aircraft: Aircraft) -> bool:
        """Добавить самолёт, если записи с таким ICAO24 ещё нет."""
        records = self._read()
        if any(item.get("icao24") == aircraft.icao24 for item in records):
            return False
        records.append(aircraft.to_dict())
        self._write(records)
        return True

    def add_many(self, aircraft: list[Aircraft]) -> int:
        """Добавить несколько самолётов и вернуть количество новых записей."""
        records = self._read()
        known = {item.get("icao24") for item in records}
        additions = [item.to_dict() for item in aircraft if item.icao24 not in known]
        if additions:
            self._write(records + additions)
        return len(additions)

    def get_aircraft(self, **criteria: Any) -> list[Aircraft]:
        """Получить самолёты, которые подходят под заданные критерии."""
        records = self._read()
        filtered = [
            item
            for item in records
            if all(item.get(field) == value for field, value in criteria.items())
        ]
        return [Aircraft.from_dict(item) for item in filtered]

    def delete_aircraft(self, aircraft: Aircraft) -> bool:
        """Удалить самолёт из хранилища по ICAO24."""
        records = self._read()
        retained = [item for item in records if item.get("icao24") != aircraft.icao24]
        if len(retained) == len(records):
            return False
        self._write(retained)
        return True

    # Имена из формулировки задания.
    add_aeroplane = add_aircraft
    delete_aeroplane = delete_aircraft
