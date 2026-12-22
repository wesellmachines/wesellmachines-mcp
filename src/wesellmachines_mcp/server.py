"""Model Context Protocol (MCP) stdio server for WeSellMachines.com."""

from __future__ import annotations

import json
from typing import Literal

from mcp.server.fastmcp import FastMCP

from .client import WSMClient

mcp = FastMCP(
    name="wesellmachines",
    instructions=(
        "WeSellMachines.com live used industrial machinery stock search, active buyer demand "
        "(sourcing-now), and human-reviewed B2B RFQ intake. Always rely on returned canonical "
        "public_url and freshness fields; never fabricate machine listings or prices."
    ),
)

_client = WSMClient()


def _format_json(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


@mcp.tool()
async def search_wsm_stock(
    brand: str | None = None,
    model: str | None = None,
    year_min: int | None = None,
    category: str | None = None,
    country: str | None = None,
    q: str | None = None,
    limit: int | None = None,
) -> str:
    """Search 1,150+ live public used industrial machinery listings on WeSellMachines.com.

    Filter by brand (e.g. 'Mazak', 'Biesse', 'SCM'), model, minimum manufacturing year,
    category (e.g. 'Lathes', 'CNC-Processing machines'), ISO country code (e.g. 'PL', 'DE'),
    or free-text query `q`. Returns verified snapshot matches with canonical public_url,
    price, currency, and freshness (or an empty matches list when nothing matches).
    """
    result = await _client.search_stock(
        brand=brand,
        model=model,
        year_min=year_min,
        category=category,
        country=country,
        q=q,
        limit=limit,
    )
    return _format_json(result)


@mcp.tool()
async def get_wsm_machine_details(machine_id: str) -> str:
    """Retrieve public metadata and technical summary for a single WeSellMachines.com listing.

    Args:
        machine_id: Listing ID returned by search_wsm_stock (e.g. 'wsm-2355').
    """
    result = await _client.get_machine_details(machine_id)
    return _format_json(result)


@mcp.tool()
async def list_sourcing_now() -> str:
    """List active industrial machinery buyer demand beacons (sourcing-now).

    Returns brands, minimum years, categories, and technical requirements that buyers are
    actively trying to source across Europe right now.
    """
    result = await _client.list_sourcing_now()
    return _format_json(result)


@mcp.tool()
async def submit_rfq(
    email: str,
    machine_id: str | None = None,
    category: str | None = None,
    model: str | None = None,
    min_year: int | None = None,
    budget: float | None = None,
    currency: Literal["EUR", "USD"] = "EUR",
    country: str | None = None,
    urgency: Literal["Standard", "Priority", "Critical"] = "Standard",
    company: str | None = None,
    notes: str | None = None,
) -> str:
    """Submit a buyer Request for Quote (RFQ) into human engineering review.

    Every RFQ enters PENDING_HUMAN_REVIEW with Spartacus Machinery Sp. z o.o. engineers —
    zero automated emails are sent to sellers. Confirm with the user before submitting.
    """
    result = await _client.submit_rfq(
        email=email,
        machine_id=machine_id,
        category=category,
        model=model,
        min_year=min_year,
        budget=budget,
        currency=currency,
        country=country,
        urgency=urgency,
        company=company,
        notes=notes,
    )
    return _format_json(result)


@mcp.resource("wsm://sourcing-now")
async def sourcing_now_resource() -> str:
    """Live snapshot of active machinery buyer demand on WeSellMachines.com."""
    result = await _client.list_sourcing_now()
    return _format_json(result)


def main() -> None:
    """Run the WeSellMachines MCP server over stdio."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
