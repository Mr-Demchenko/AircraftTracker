from __future__ import annotations

import pytest

from src.models import Aircraft


def test_aircraft_validation_and_properties() -> None:
    item = Aircraft("ABC123", " UAL1621 ", "United States", 268.79, 10203.18)
    assert item.icao24 == "abc123"
    assert item.callsign == "UAL1621"
    with pytest.raises(ValueError):
        Aircraft("bad", "X", "Spain", 1, 1)
    with pytest.raises(ValueError):
        Aircraft("abc123", "X", "Spain", -1, 1)


def test_comparisons(aircraft: list[Aircraft]) -> None:
    assert aircraft[0] > aircraft[1]
    assert aircraft[2].is_higher_than(aircraft[0])
    assert Aircraft.from_dict(aircraft[0].to_dict()) == aircraft[0]


def test_state_vector_cast_skips_invalid() -> None:
    state = ["abc123", "TEST", "Spain", 0, 0, -3.0, 40.0, 10000, False, 250]
    result = Aircraft.cast_to_object_list([state, ["short"]])
    assert len(result) == 1
    assert result[0].altitude == 10000
