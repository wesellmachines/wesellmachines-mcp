"""Command-line interface (`wsm`) for searching WeSellMachines.com live stock."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from collections.abc import Sequence

from .client import WSMClient, WSMClientError


def _format_price(price: float | None, currency: str | None) -> str:
    if price is None:
        return "Price on request"
    cur = currency or "EUR"
    return f"{price:,.0f} {cur}".replace(",", " ")


def _print_search_results(data: dict) -> None:
    matches = data.get("matches") or []
    total = data.get("total_matches", len(matches))
    freshness = data.get("freshness", "unknown")
    snapshot = data.get("snapshot_generated_at", "unknown")
    print(f"Matches: {len(matches)} shown / {total} total (freshness: {freshness}, snapshot: {snapshot})")
    if not matches:
        print("No matching machines found in current public stock snapshot.")
        return
    print("-" * 88)
    for item in matches:
        mid = item.get("machine_id", "?")
        year = item.get("year") or "n/a"
        country = item.get("country") or "n/a"
        price = _format_price(item.get("price"), item.get("currency"))
        title = item.get("title") or f"{item.get('brand', '')} {item.get('model', '')}".strip()
        url = item.get("public_url", "")
        print(f"[{mid}] {title}")
        print(f"  Year: {year} | Country: {country} | Price: {price}")
        if url:
            print(f"  URL: {url}")


def _print_details(data: dict) -> None:
    machine = data.get("machine") or {}
    if not machine:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    print(f"[{machine.get('machine_id')}] {machine.get('title')}")
    print(
        f"Brand: {machine.get('brand') or 'n/a'} | Model: {machine.get('model') or 'n/a'} | "
        f"Year: {machine.get('year') or 'n/a'} | Country: {machine.get('country') or 'n/a'}"
    )
    print(f"Category: {machine.get('category') or 'n/a'} | Price: {_format_price(machine.get('price'), machine.get('currency'))}")
    if machine.get("public_url"):
        print(f"URL: {machine['public_url']}")
    if machine.get("summary"):
        print(f"\nSummary:\n{machine['summary']}")


def _print_sourcing_now(data: dict) -> None:
    requests = data.get("requests") or []
    print(f"Active buyer sourcing requests: {data.get('total_active', len(requests))} (updated: {data.get('updated_at', 'n/a')})")
    print("-" * 88)
    for req in requests:
        year_min = req.get("year_min")
        year_str = f">= {year_min}" if year_min else "any year"
        print(f"[{req.get('id')}] {req.get('brand')} ({year_str}, region: {req.get('region', 'EU')})")
        cats = ", ".join(req.get("categories") or [])
        if cats:
            print(f"  Categories: {cats}")
        if req.get("notes"):
            print(f"  Notes: {req['notes']}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wsm",
        description="Search live used industrial machinery stock on WeSellMachines.com.",
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help="Override API base URL (default: https://agent.a2machine.com or $WSM_API_BASE_URL).",
    )
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output raw JSON.")

    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search live public stock listings.")
    p_search.add_argument("--brand", help="Manufacturer brand (e.g. Mazak, Biesse, SCM).")
    p_search.add_argument("--model", help="Machine model name or substring.")
    p_search.add_argument("--year-min", type=int, help="Minimum manufacturing year.")
    p_search.add_argument("--category", help="Machinery category filter.")
    p_search.add_argument("--country", help="ISO-2 country code (e.g. PL, DE, IT).")
    p_search.add_argument("-q", "--query", dest="q", help="Free-text search query.")
    p_search.add_argument("--limit", type=int, help="Maximum number of results to display.")

    p_details = sub.add_parser("details", help="Get technical summary for a listing ID.")
    p_details.add_argument("machine_id", help="Listing ID (e.g. wsm-2355).")

    sub.add_parser("sourcing-now", help="List active machinery buyer demand beacons.")
    sub.add_parser("health", help="Check upstream API health.")

    p_rfq = sub.add_parser("rfq", help="Submit a buyer Request for Quote (human engineering review).")
    p_rfq.add_argument("--email", required=True, help="Buyer contact email (required).")
    p_rfq.add_argument("--machine-id", help="Optional WSM listing ID (e.g. wsm-2355).")
    p_rfq.add_argument("--category", help="Desired machinery category.")
    p_rfq.add_argument("--model", help="Desired brand/model.")
    p_rfq.add_argument("--min-year", type=int, help="Minimum acceptable manufacturing year.")
    p_rfq.add_argument("--budget", type=float, help="Target budget amount.")
    p_rfq.add_argument("--currency", choices=["EUR", "USD"], default="EUR")
    p_rfq.add_argument("--country", help="Destination country.")
    p_rfq.add_argument("--urgency", choices=["Standard", "Priority", "Critical"], default="Standard")
    p_rfq.add_argument("--company", help="Buyer company name.")
    p_rfq.add_argument("--notes", help="Additional technical requirements.")

    return parser


async def _run(args: argparse.Namespace) -> int:
    client = WSMClient(base_url=args.base_url)
    if args.command == "search":
        data = await client.search_stock(
            brand=args.brand,
            model=args.model,
            year_min=args.year_min,
            category=args.category,
            country=args.country,
            q=args.q,
            limit=args.limit,
        )
        if args.as_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            _print_search_results(data)
    elif args.command == "details":
        data = await client.get_machine_details(args.machine_id)
        if args.as_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            _print_details(data)
    elif args.command == "sourcing-now":
        data = await client.list_sourcing_now()
        if args.as_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            _print_sourcing_now(data)
    elif args.command == "health":
        data = await client.health()
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.command == "rfq":
        data = await client.submit_rfq(
            email=args.email,
            machine_id=args.machine_id,
            category=args.category,
            model=args.model,
            min_year=args.min_year,
            budget=args.budget,
            currency=args.currency,
            country=args.country,
            urgency=args.urgency,
            company=args.company,
            notes=args.notes,
        )
        print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


def main(argv: Sequence[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        code = asyncio.run(_run(args))
    except (WSMClientError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    sys.exit(code)


if __name__ == "__main__":
    main()
