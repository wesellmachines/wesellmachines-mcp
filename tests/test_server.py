"""Unit tests for the FastMCP server tools and resources."""

from __future__ import annotations

import json

import httpx
import respx

from wesellmachines_mcp import server


@respx.mock
async def test_mcp_search_tool_returns_json() -> None:
    respx.get("https://agent.a2machine.com/v1/machines/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "skill": "search_wsm_stock",
                "total_matches": 1,
                "returned": 1,
                "freshness": "fresh",
                "matches": [{"machine_id": "wsm-2355", "brand": "SCM", "model": "Accord 30 fx"}],
            },
        )
    )

    raw = await server.search_wsm_stock(brand="SCM")
    parsed = json.loads(raw)
    assert parsed["returned"] == 1
    assert parsed["matches"][0]["machine_id"] == "wsm-2355"


@respx.mock
async def test_mcp_details_and_sourcing_resource() -> None:
    respx.get("https://agent.a2machine.com/v1/machines/wsm-2355").mock(
        return_value=httpx.Response(
            200,
            json={"machine_id": "wsm-2355", "found": True, "machine": {"brand": "SCM"}},
        )
    )
    respx.get("https://agent.a2machine.com/v1/sourcing-now").mock(
        return_value=httpx.Response(
            200,
            json={"status": "ok", "total_active": 2, "requests": []},
        )
    )

    details = json.loads(await server.get_wsm_machine_details("wsm-2355"))
    assert details["found"] is True

    sourcing = json.loads(await server.sourcing_now_resource())
    assert sourcing["total_active"] == 2
