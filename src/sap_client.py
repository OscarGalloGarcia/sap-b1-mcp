from __future__ import annotations

import time
from os import getenv
from typing import Any
from urllib.parse import urljoin

import httpx


class SAPClientError(RuntimeError):
    """Error legible para respuestas de SAP B1 Service Layer."""


class SAPClient:
    def __init__(self) -> None:
        self.base_url = self._require_env("SAP_BASE_URL").rstrip("/") + "/"
        self.company_db = self._require_env("SAP_COMPANY_DB")
        self.username = self._require_env("SAP_USERNAME")
        self.password = self._require_env("SAP_PASSWORD")
        self.verify = self._parse_verify(getenv("SAP_VERIFY_SSL", "true"))
        self.session_refresh_seconds = 25 * 60
        self.last_login_at = 0.0
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            verify=self.verify,
            timeout=30.0,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )

    @staticmethod
    def _require_env(name: str) -> str:
        value = getenv(name)
        if not value:
            raise SAPClientError(f"Missing environment variable: {name}")
        return value

    @staticmethod
    def _parse_verify(raw_value: str) -> bool | str:
        normalized = raw_value.strip().lower()
        if normalized in {"false", "0", "no"}:
            return False
        if normalized in {"true", "1", "yes", ""}:
            return True
        return raw_value

    async def login(self) -> dict[str, Any]:
        payload = {
            "CompanyDB": self.company_db,
            "UserName": self.username,
            "Password": self.password,
        }
        response = await self._client.post("Login", json=payload)
        if response.is_error:
            raise self._build_error(response)

        self.last_login_at = time.monotonic()
        data = response.json()
        if "B1SESSION" not in self._client.cookies:
            raise SAPClientError("SAP login succeeded but B1SESSION cookie was not returned")
        return data

    async def close(self) -> None:
        await self._client.aclose()

    async def _ensure_session(self) -> None:
        session_age = time.monotonic() - self.last_login_at
        has_session = "B1SESSION" in self._client.cookies
        if not has_session or session_age >= self.session_refresh_seconds:
            await self.login()

    async def get(self, endpoint: str, **params: Any) -> dict[str, Any]:
        return await self._request("GET", endpoint, params=params)

    async def post(self, endpoint: str, body: dict[str, Any]) -> dict[str, Any]:
        return await self._request("POST", endpoint, json=body)

    async def _request(self, method: str, endpoint: str, retry_on_401: bool = True, **kwargs: Any) -> dict[str, Any]:
        await self._ensure_session()
        response = await self._client.request(method, self._normalize_endpoint(endpoint), **kwargs)

        if response.status_code == 401 and retry_on_401:
            await self.login()
            response = await self._client.request(method, self._normalize_endpoint(endpoint), **kwargs)

        if response.is_error:
            raise self._build_error(response)

        return response.json()

    def _normalize_endpoint(self, endpoint: str) -> str:
        if endpoint.startswith("http://") or endpoint.startswith("https://"):
            return endpoint
        return urljoin(self.base_url, endpoint.lstrip("/"))

    def _build_error(self, response: httpx.Response) -> SAPClientError:
        message = f"SAP request failed with status {response.status_code}"
        try:
            payload = response.json()
        except ValueError:
            payload = None

        if isinstance(payload, dict):
            error = payload.get("error", {})
            sap_message = error.get("message", {}) if isinstance(error, dict) else {}
            value = sap_message.get("value") if isinstance(sap_message, dict) else None
            if value:
                message = f"{message}: {value}"

        return SAPClientError(message)
