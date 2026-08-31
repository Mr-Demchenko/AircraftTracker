from __future__ import annotations

from unittest.mock import Mock

import pytest
import requests

from src.api import AircraftAPI, APIError


def response(payload, status: int = 200) -> Mock:
    result = Mock()
    result.json.return_value = payload
    result.raise_for_status.side_effect = (
        None if status < 400 else requests.HTTPError(status)
    )
    return result


def test_country_bounds_and_aircraft(monkeypatch) -> None:
    session = Mock()
    session.request.side_effect = [
        response([{"boundingbox": ["36", "44", "-10", "4"]}]),
        response(
            {
                "states": [
                    ["abc123", "TEST", "Spain", 0, 0, -3.0, 40.0, 10000, False, 250]
                ]
            }
        ),
    ]
    monkeypatch.delenv("OPENSKY_CLIENT_ID", raising=False)
    api = AircraftAPI(session)
    items = api.get_aircraft("Spain")
    assert len(items) == 1
    assert items[0].origin_country == "Spain"
    assert session.request.call_args_list[1].kwargs["params"] == {
        "lamin": 36.0,
        "lomin": -10.0,
        "lamax": 44.0,
        "lomax": 4.0,
    }


def test_country_not_found() -> None:
    session = Mock()
    session.request.return_value = response([])
    with pytest.raises(APIError):
        AircraftAPI(session).get_country_bounds("Atlantis")


def test_request_error_is_wrapped() -> None:
    session = Mock()
    session.request.side_effect = requests.Timeout("slow")
    with pytest.raises(APIError):
        AircraftAPI(session).get_country_bounds("Spain")


def test_oauth_token(monkeypatch) -> None:
    session = Mock()
    session.request.return_value = response(
        {"access_token": "secret", "expires_in": 1800}
    )
    monkeypatch.setenv("OPENSKY_CLIENT_ID", "id")
    monkeypatch.setenv("OPENSKY_CLIENT_SECRET", "secret")
    api = AircraftAPI(session)
    assert api._access_token() == "secret"
    assert api._access_token() == "secret"
    assert session.request.call_count == 1
