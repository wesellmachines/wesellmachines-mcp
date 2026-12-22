"""Unit tests for WSMClient."""

from __future__ import annotations

import httpx
import pytest
import respx

from wesellmachines_mcp.client import WSMClient, WSMClientError


@respx.mock
async def test_search_stock_filters_and_limit() -> None:
    route = respx.get("https://agent.a2machine.com/v1/machines/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "skill": "search_wsm_stock",
                "total_matches": 2,
                "returned": 2,
                "freshness": "fresh",
                "matches": [
                    {"machine_id": "wsm-1812", "brand": "MAZAK", "price": 46750.0, "currency": "EUR"},
                    {"machine_id": "wsm-1826", "brand": "MAZAK", "price": 36000.0, "currency": "EUR"},
                ],
            },
        )
    )

    client = WSMClient()
    result = await client.search_stock(brand="Mazak", country="PL", limit=1)

    assert route.called
    assert dict(route.calls.last.request.url.params) == {"brand": "Mazak", "country": "PL"}
    assert result["returned"] == 1
    assert len(result["matches"]) == 1
    assert result["matches"][0]["machine_id"] == "wsm-1812"


@respx.mock
async def test_get_machine_details_not_found() -> None:
    respx.get("https://agent.a2machine.com/v1/machines/wsm-999999").mock(
        return_value=httpx.Response(404, json={"detail": "Machine not found"})
    )

    client = WSMClient()
    with pytest.raises(WSMClientError) as exc_info:
        await client.get_machine_details("wsm-999999")

    assert exc_info.value.status_code == 404


async def test_get_machine_details_empty_id_raises() -> None:
    client = WSMClient()
    with pytest.raises(ValueError):
        await client.get_machine_details("   ")


@respx.mock
async def test_list_sourcing_now() -> None:
    respx.get("https://agent.a2machine.com/v1/sourcing-now").mock(
        return_value=httpx.Response(
            200,
            json={
                "skill": "list_sourcing_now",
                "status": "ok",
                "total_active": 1,
                "requests": [{"id": "WANT-2026-BIESSE-01", "brand": "Biesse", "year_min": 2017}],
            },
        )
    )

    client = WSMClient()
    data = await client.list_sourcing_now()
    assert data["total_active"] == 1
    assert data["requests"][0]["id"] == "WANT-2026-BIESSE-01"


@respx.mock
async def test_submit_rfq_payload_and_validation() -> None:
    route = respx.post("https://agent.a2machine.com/v1/rfq").mock(
        return_value=httpx.Response(
            201,
            json={"status": "PENDING_HUMAN_REVIEW", "reference_id": "RFQ-TEST-001"},
        )
    )

    client = WSMClient()
    result = await client.submit_rfq(
        email="buyer@factory.example",
        machine_id="wsm-2355",
        budget=50000,
        currency="EUR",
        urgency="Priority",
    )
    assert route.called
    assert result["status"] == "PENDING_HUMAN_REVIEW"

    with pytest.raises(ValueError):
        await client.submit_rfq(email="not-an-email")

    with pytest.raises(ValueError):
        await client.submit_rfq(email="buyer@factory.example", currency="PLN")
