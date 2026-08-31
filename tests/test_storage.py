from __future__ import annotations

import json

import pytest

from src.storage import JSONSaver


def test_add_get_delete(aircraft, tmp_path) -> None:
    saver = JSONSaver(tmp_path / "aircraft.json")
    assert saver.add_aircraft(aircraft[0]) is True
    assert saver.add_aircraft(aircraft[0]) is False
    assert saver.add_many(aircraft) == 2
    assert len(saver.get_aircraft(origin_country="Spain")) == 2
    assert saver.delete_aircraft(aircraft[0]) is True
    assert saver.delete_aircraft(aircraft[0]) is False


def test_invalid_json(tmp_path) -> None:
    path = tmp_path / "broken.json"
    path.write_text("not-json", encoding="utf-8")
    with pytest.raises(ValueError):
        JSONSaver(path).get_aircraft()


def test_invalid_root(tmp_path) -> None:
    path = tmp_path / "wrong.json"
    path.write_text(json.dumps({"item": 1}), encoding="utf-8")
    with pytest.raises(ValueError):
        JSONSaver(path).get_aircraft()
