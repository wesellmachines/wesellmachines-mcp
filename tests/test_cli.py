"""Unit tests for the `wsm` CLI."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from wesellmachines_mcp.cli import main


@respx.mock
def test_cli_search_human_and_json(capsys: pytest.CaptureFixture[str]) -> None:
    respx.get("https://agent.a2machine.com/v1/machines/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "skill": "search_wsm_stock",
                "total_matches": 1,
                "returned": 1,
                "snapshot_generated_at": "2026-12-22T23:00:02Z",
                "freshness": "fresh",
                "matches": [
                    {
                        "machine_id": "wsm-1826",
                        "brand": "MAZAK",
                        "model": "QTN 100MS",
                        "year": 2006,
                        "country": "PL",
                        "price": 36000.0,
                        "currency": "EUR",
                        "title": "Precision CNC Lathe Mazak Quick Turn Nexus 100MS",
                        "public_url": "https://www.wesellmachines.com/ad-1826/",
                    }
                ],
            },
        )
    )

    with pytest.raises(SystemExit) as exc:
        main(["search", "--brand", "Mazak"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    assert "wsm-1826" in out
    assert "36 000 EUR" in out

    with pytest.raises(SystemExit) as exc:
        main(["--json", "search", "--brand", "Mazak"])
    assert exc.value.code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["matches"][0]["machine_id"] == "wsm-1826"
