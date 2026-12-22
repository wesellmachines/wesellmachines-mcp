"""HTTP client for the public WeSellMachines.com / A2 Machine stock & RFQ API."""

from __future__ import annotations

import os
from typing import Any

import httpx

DEFAULT_BASE_URL = "https://agent.a2machine.com"
DEFAULT_TIMEOUT = 20.0
USER_AGENT = "wesellmachines-mcp/0.1.0 (+https://github.com/wesellmachines/wesellmachines-mcp)"


class WSMClientError(RuntimeError):
    """Raised when the upstream WeSellMachines / A2 Machine API returns an error."""

    def __init__(self, message: str, status_code: int | None = None, payload: Any = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


def _clean_params(params: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in params.items() if v is not None and v != ""}


class WSMClient:
    """Async client wrapping the public OpenAPI 3.1 endpoints at agent.a2machine.com."""

    def __init__(
        self,
        base_url: str | None = None,
        timeout: float | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.base_url = (base_url or os.getenv("WSM_API_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        if timeout is None:
            timeout = float(os.getenv("WSM_API_TIMEOUT", str(DEFAULT_TIMEOUT)))
        self.timeout = timeout
        self._transport = transport

    def _build_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            transport=self._transport,
        )

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        try:
            async with self._build_client() as client:
                response = await client.request(
                    method,
                    path,
                    params=_clean_params(params or {}),
                    json=json_body,
                )
        except httpx.HTTPError as exc:
            raise WSMClientError(f"Network error contacting {self.base_url}{path}: {exc}") from exc

        try:
            data = response.json()
        except ValueError:
            data = {"raw": response.text}

        if response.status_code >= 400:
            detail = data.get("detail") or data.get("error") or response.reason_phrase
            raise WSMClientError(
                f"API returned HTTP {response.status_code} for {path}: {detail}",
                status_code=response.status_code,
                payload=data,
            )

        if not isinstance(data, dict):
            return {"data": data}
        return data

    async def health(self) -> dict[str, Any]:
        """Check upstream API health."""
        return await self._request("GET", "/healthz")

    async def search_stock(
        self,
        *,
        brand: str | None = None,
        model: str | None = None,
        year_min: int | None = None,
        category: str | None = None,
        country: str | None = None,
        q: str | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        """Search live public used industrial machinery listings on WeSellMachines.com."""
        data = await self._request(
            "GET",
            "/v1/machines/search",
            params={
                "brand": brand,
                "model": model,
                "year_min": year_min,
                "category": category,
                "country": country,
                "q": q,
            },
        )
        if limit is not None and limit > 0 and isinstance(data.get("matches"), list):
            data = dict(data)
            data["matches"] = data["matches"][:limit]
            data["returned"] = len(data["matches"])
        return data

    async def get_machine_details(self, machine_id: str) -> dict[str, Any]:
        """Fetch verified metadata and technical summary for a listing ID (e.g. wsm-2355)."""
        cleaned = machine_id.strip()
        if not cleaned:
            raise ValueError("machine_id must not be empty")
        return await self._request("GET", f"/v1/machines/{cleaned}")

    async def list_sourcing_now(self) -> dict[str, Any]:
        """Fetch active buyer demand beacons (machines buyers are currently sourcing)."""
        return await self._request("GET", "/v1/sourcing-now")

    async def submit_rfq(
        self,
        *,
        email: str,
        machine_id: str | None = None,
        category: str | None = None,
        model: str | None = None,
        min_year: int | None = None,
        budget: float | None = None,
        currency: str = "EUR",
        country: str | None = None,
        urgency: str = "Standard",
        company: str | None = None,
        notes: str | None = None,
    ) -> dict[str, Any]:
        """Submit a buyer Request for Quote into human engineering review (PENDING_HUMAN_REVIEW)."""
        cleaned_email = email.strip()
        if not cleaned_email or "@" not in cleaned_email:
            raise ValueError("A valid buyer email address is required for submit_rfq.")
        if currency not in ("EUR", "USD"):
            raise ValueError("currency must be 'EUR' or 'USD'")
        if urgency not in ("Standard", "Priority", "Critical"):
            raise ValueError("urgency must be 'Standard', 'Priority', or 'Critical'")

        payload = _clean_params(
            {
                "email": cleaned_email,
                "machine_id": machine_id,
                "category": category,
                "model": model,
                "min_year": min_year,
                "budget": budget,
                "currency": currency,
                "country": country,
                "urgency": urgency,
                "company": company,
                "notes": notes,
            }
        )
        return await self._request("POST", "/v1/rfq", json_body=payload)
