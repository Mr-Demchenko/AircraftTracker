from __future__ import annotations

import pytest

from src.utils import (
    filter_by_altitude,
    filter_by_registration_country,
    get_top_aircraft,
    sort_by_altitude,
)


def test_filters_and_sorting(aircraft) -> None:
    assert len(filter_by_registration_country(aircraft, ["spain"])) == 2
    assert len(filter_by_altitude(aircraft, 9000, 13000)) == 2
    assert sort_by_altitude(aircraft)[0].altitude == 12000
    assert len(get_top_aircraft(aircraft, 2)) == 2


def test_invalid_ranges(aircraft) -> None:
    with pytest.raises(ValueError):
        filter_by_altitude(aircraft, 100, 50)
    with pytest.raises(ValueError):
        get_top_aircraft(aircraft, 0)
