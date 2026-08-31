"""Интеграция с Nominatim и OpenSky REST API."""

from __future__ import annotations

import os
import time
from typing import Any

import requests

from src.abstract_api import ExternalAircraftAPI
from src.models import Aircraft


class APIError(RuntimeError):
    """Понятная ошибка внешней интеграции."""


class AircraftAPI(ExternalAircraftAPI):
    """Клиент для получения границ страны и списка самолётов из внешних API."""

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OPENSKY_URL = "https://opensky-network.org/api/states/all"
    TOKEN_URL = (
        "https://auth.opensky-network.org/auth/realms/opensky-network/"
        "protocol/openid-connect/token"
    )

    def __init__(self, session: requests.Session | None = None) -> None:
        """Создать API-клиент с переданной или новой HTTP-сессией."""
        self._session = session or requests.Session()
        self._timeout = float(os.getenv("REQUEST_TIMEOUT", "15"))
        self._user_agent = os.getenv(
            "APP_USER_AGENT", "AircraftTracker/1.0 (educational project)"
        )
        self._client_id = os.getenv("OPENSKY_CLIENT_ID")
        self._client_secret = os.getenv("OPENSKY_CLIENT_SECRET")
        self._token: str | None = None
        self._token_expires_at = 0.0

    def _request_json(self, method: str, url: str, **kwargs: Any) -> Any:
        """Выполнить HTTP-запрос и вернуть JSON-ответ."""
        try:
            response = self._session.request(
                method, url, timeout=self._timeout, **kwargs
            )
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ValueError) as error:
            raise APIError(f"Ошибка запроса к {url}: {error}") from error

    def _access_token(self) -> str | None:
        """Вернуть OAuth2-токен OpenSky, если данные авторизации заданы."""
        if not self._client_id or not self._client_secret:
            return None
        if self._token and time.time() < self._token_expires_at:
            return self._token
        payload = self._request_json(
            "POST",
            self.TOKEN_URL,
            data={
                "grant_type": "client_credentials",
                "client_id": self._client_id,
                "client_secret": self._client_secret,
            },
        )
        self._token = str(payload["access_token"])
        self._token_expires_at = time.time() + max(
            int(payload.get("expires_in", 1800)) - 30, 1
        )
        return self._token

    def get_country_bounds(self, country: str) -> tuple[float, float, float, float]:
        """Получить географические границы страны через Nominatim."""
        if not country.strip():
            raise ValueError("Название страны не может быть пустым")
        payload = self._request_json(
            "GET",
            self.NOMINATIM_URL,
            params={"country": country.strip(), "format": "jsonv2", "limit": 1},
            headers={"User-Agent": self._user_agent, "Accept-Language": "en"},
        )
        if not payload:
            raise APIError(f"Страна не найдена: {country}")
        try:
            south, north, west, east = map(float, payload[0]["boundingbox"])
        except (KeyError, TypeError, ValueError, IndexError) as error:
            raise APIError("Nominatim вернул некорректные границы") from error
        return south, north, west, east

    def get_aircraft(self, country: str) -> list[Aircraft]:
        """Получить список самолётов, находящихся в границах страны."""
        south, north, west, east = self.get_country_bounds(country)
        token = self._access_token()
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        payload = self._request_json(
            "GET",
            self.OPENSKY_URL,
            params={"lamin": south, "lomin": west, "lamax": north, "lomax": east},
            headers=headers,
        )
        return Aircraft.cast_to_object_list(payload.get("states") or [])


# Совместимость с формулировкой учебного задания.
AeroplanesAPI = AircraftAPI
