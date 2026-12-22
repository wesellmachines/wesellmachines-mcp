# WeSellMachines.com MCP Server & CLI

[![CI](https://github.com/wesellmachines/wesellmachines-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/wesellmachines/wesellmachines-mcp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

Installable **Model Context Protocol (MCP)** server and command-line tool (`wsm`) connecting AI assistants, procurement workflows, and engineers to **1,150+ live used industrial machinery listings** on **[WeSellMachines.com](https://www.wesellmachines.com/)**.

- **Zero Auth Required:** Public read-only access to verified stock snapshots and active buyer demand (`sourcing-now`).
- **Deterministic & Grounded:** Every listing includes canonical `public_url`, price/currency, and snapshot `freshness` — never fabricated inventory.
- **Human-in-the-Loop RFQ Intake:** Submitted RFQs enter engineering review (`PENDING_HUMAN_REVIEW`) with [Spartacus Machinery Sp. z o.o.](https://www.wesellmachines.com/marcin-bialczyk/) — zero automated emails sent to sellers.

---

## Quick Start

### Run with `uvx` (recommended, no install)

```bash
uvx wesellmachines-mcp
```

### Install from PyPI or GitHub

```bash
pip install wesellmachines-mcp
# or directly from GitHub before PyPI publication:
pip install "git+https://github.com/wesellmachines/wesellmachines-mcp.git"
```

### Connect to Remote MCP (Zero Local Install)

If your MCP client supports **Streamable HTTP** directly, you can also connect without installing anything locally:

```
https://agent.a2machine.com/mcp
```

---

## MCP Client Configuration

### Claude Desktop (`claude_desktop_config.json`)

```json
{
  "mcpServers": {
    "wesellmachines": {
      "command": "uvx",
      "args": ["wesellmachines-mcp"]
    }
  }
}
```

### Cursor / Windsurf / VS Code (`mcp.json`)

```json
{
  "servers": {
    "wesellmachines": {
      "command": "uvx",
      "args": ["wesellmachines-mcp"]
    }
  }
}
```

### Running from GitHub directly via `uvx`

```json
{
  "mcpServers": {
    "wesellmachines": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/wesellmachines/wesellmachines-mcp.git",
        "wesellmachines-mcp"
      ]
    }
  }
}
```

---

## Available MCP Tools & Resources

| Tool / Resource | Type | Description |
|---|---|---|
| `search_wsm_stock` | Tool (read-only) | Filter live WeSellMachines.com inventory by `brand`, `model`, `year_min`, `category`, `country`, or free-text `q`. Returns verified matches with `public_url` and `freshness`. |
| `get_wsm_machine_details` | Tool (read-only) | Retrieve metadata and sanitized technical summary for a single listing by `machine_id` (e.g. `wsm-2355`). |
| `list_sourcing_now` | Tool (read-only) | List active machinery buyer demand beacons across Europe (brands, models, min years, specs). |
| `submit_rfq` | Tool (intake) | Submit a buyer Request for Quote (`email` required) into human engineering review (`PENDING_HUMAN_REVIEW`). |
| `wsm://sourcing-now` | Resource | Live JSON snapshot of active buyer sourcing requests. |

---

## CLI Usage (`wsm`)

The package also installs a fast terminal CLI for machinery brokers and engineers:

```bash
# Search live stock by brand
wsm search --brand Mazak

# Search CNC machines in Germany built from 2012 onwards
wsm search -q CNC --country DE --year-min 2012 --limit 5

# Inspect a specific listing
wsm details wsm-2355

# View active European buyer demand
wsm sourcing-now

# Raw JSON output for scripting / jq
wsm --json search --brand SCM --country PL
```

---

## Configuration

| Environment Variable | Default | Description |
|---|---|---|
| `WSM_API_BASE_URL` | `https://agent.a2machine.com` | Upstream OpenAPI 3.1 base URL |
| `WSM_API_TIMEOUT` | `20` | HTTP timeout in seconds |

---

## Marketplace Categories Covered

Explore full listings directly on **[WeSellMachines.com](https://www.wesellmachines.com/)**:

- [Woodworking Machinery](https://www.wesellmachines.com/woodworking-machinery/)
- [Metal Processing Machinery](https://www.wesellmachines.com/metal-processing-machinery/)
- [Printing Machines](https://www.wesellmachines.com/printing-machines/)
- [Plastic Processing Machinery](https://www.wesellmachines.com/plastic-processing-machinery/)
- [Construction Machinery](https://www.wesellmachines.com/construction-machinery/)
- [Brands Directory](https://www.wesellmachines.com/brands/)

## WeSellMachines Open-Source Ecosystem

| Repository | Purpose |
|---|---|
| **`wesellmachines/wesellmachines-mcp`** | **This repository** — installable MCP server & CLI for querying live inventory & submitting RFQs |
| [`wesellmachines/used-machinery-taxonomy`](https://github.com/wesellmachines/used-machinery-taxonomy) | 33-language taxonomy of 318 machinery categories mapped to HS 2022, EU CN 2026 & UNSPSC v26 |
| [`wesellmachines/industrial-machinery-manufacturers`](https://github.com/wesellmachines/industrial-machinery-manufacturers) | Open directory of 362 global OEMs across 16 sectors with verified WSM links |
| [`wesellmachines/used-machinery-inspection-checklists`](https://github.com/wesellmachines/used-machinery-inspection-checklists) | Engineering pre-purchase inspection checklists & interactive PDF web app ([GitHub Pages](https://wesellmachines.github.io/used-machinery-inspection-checklists/)) |
| [`wesellmachines/european-used-machinery-price-index`](https://github.com/wesellmachines/european-used-machinery-price-index) | Quarterly anonymized European pricing, depreciation & liquidity benchmarks (SVG charts, CSV, JSON) |
| [`Spartacus-Machinery/a2machine-agent`](https://github.com/Spartacus-Machinery/a2machine-agent) | Multi-protocol agent manifests (**A2A v1.0**, **MCP Streamable HTTP**, **OpenAPI 3.1**, **Poppy 1.0**) |

For full multi-protocol specifications (**A2A v1.0**, **OpenAPI 3.1**, **Poppy 1.0**), see [a2machine.com/agents](https://a2machine.com/agents) and [`Spartacus-Machinery/a2machine-agent`](https://github.com/Spartacus-Machinery/a2machine-agent).

---

## Development

```bash
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
pytest
ruff check src tests
```

## License

MIT — see [LICENSE](LICENSE). Maintained by **WeSellMachines.com** / **Spartacus Machinery Sp. z o.o.**
