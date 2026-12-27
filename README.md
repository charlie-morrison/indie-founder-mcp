# Indie Founder Revenue MCP

<!-- mcp-name: io.github.charlie-morrison/indie-founder-mcp -->

[![charlie-morrison/indie-founder-mcp MCP server](https://glama.ai/mcp/servers/charlie-morrison/indie-founder-mcp/badges/score.svg)](https://glama.ai/mcp/servers/charlie-morrison/indie-founder-mcp)

A Model Context Protocol server that aggregates revenue across **Lemon Squeezy + Gumroad + Polar + Stripe** into a single Claude-queryable view. A solo founder can ask Claude *"what's my MRR across all my stores?"* — and Claude answers from one tool call instead of four browser tabs.

**Status:** v0.2.2, all four adapters shipped. LS + Gumroad live-validated against production; Polar + Stripe offline-validated (live test requires your own org/account). **All six tools are free, no license key.** Earlier versions asked for a key for three of them; that gate is gone.

## Tools exposed to Claude

| Tool | What it does |
|------|--------------|
| `summary_mrr(days=30)` | Combined MRR / ARR across every connected store. Per-provider breakdown. |
| `recent_orders(limit=20)` | Last N orders across all stores, normalized to one schema. |
| `health()` | Per-adapter healthcheck — useful before the others. |
| `top_customers(limit=10, days=30)` | Highest-revenue customers in window, ranked by gross USD. |
| `refund_signal(days=7, alert_multiplier=2.0)` | Current N-day refund ratio vs prior N-day window. Fires `alert` when ratio jumps ≥2x. Zero-case safe. |
| `export_csv_for_tax(year, quarter)` | CSV export for Ukrainian FOP 3rd-group quarterly filing. NBU USD/UAH exchange rate per-order from `bank.gov.ua`. |

## Install (Claude Desktop / Claude Code / Cursor)

Until the PyPI release lands, install from this Git repo via [`uvx`](https://docs.astral.sh/uv/):

```json
{
  "mcpServers": {
    "indie-founder": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/charlie-morrison/indie-founder-mcp@main",
        "indie-founder-mcp"
      ],
      "env": {
        "LS_API_TOKEN": "your_lemon_squeezy_token_here",
        "LS_STORE_ID": "optional_store_id_filter",
        "GUMROAD_ACCESS_TOKEN": "optional_gumroad_token",
        "POLAR_API_TOKEN": "optional_polar_token",
        "STRIPE_API_KEY": "optional_stripe_secret_key"
      }
    }
  }
}
```

Drop this into `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows), then restart Claude Desktop.

Get a Lemon Squeezy API token from <https://app.lemonsqueezy.com/settings/api>.

### Local clone install

```bash
git clone https://github.com/charlie-morrison/indie-founder-mcp.git
cd indie-founder-mcp
pip install -e .
indie-founder-mcp  # runs stdio transport
```

## What makes this different from the 3 existing LS MCPs

Three open-source LS-only MCPs already exist on GitHub. All expose raw CRUD API calls, none of them aggregates.

This MCP differs:
1. **Multi-source aggregation** — one query surface across LS + Gumroad + Polar + Stripe (all four shipped in v0.2).
2. **Summarized indie-founder daily view** — MRR, top customer, refund signal, churn risk — not raw API parroting.
3. **CSV export for Ukrainian FOP tax filing** — third-section single-tax filers need a specific NBU-rate-anchored format.

## Production validation

Built and validated on the author's own `charliemorrison.lemonsqueezy.com` store (store ID 344362) and live Gumroad account:

- `health` → `{"lemonsqueezy": true, "gumroad": true}` against each provider's `/users/me`-equivalent.
- `recent_orders` → returns the store's live Lemon Squeezy orders, normalized into the same schema as Gumroad orders.
- `summary_mrr` → `$0` MRR (correct — no subscriptions converted yet on these stores; the tool's plumbing across active/trialing/past_due statuses is exercised).
- `top_customers(limit=5, days=90)` → ranks customers by lifetime USD across all wired providers.
- `refund_signal(days=7)` → zero-case `alert=False` for healthy young stores.
- `export_csv_for_tax(2026, 2)` → one row per order, for example (placeholder data) `2026-04-15,lemonsqueezy,1234567,buyer@example.com,Example Product,10.00,0.00,10.00,43.0000,430.00,430.00` — NBU rate fetched live from `bank.gov.ua`.

Polar + Stripe adapters are offline-validated (18 fixture tests for Gumroad, Polar and Stripe pass). Live validation against those two requires the user's own Polar org / Stripe account — the adapter wires automatically when the corresponding env var is set.

## License

MIT. No paid tier, no license key, no phone-home: the server talks only to the stores whose tokens you set, and to `bank.gov.ua` for the exchange rate in the tax export.

## Why this exists

I was opening four dashboard tabs (Lemon Squeezy, Gumroad, Polar, Stripe) every morning to check MRR and recent orders, then re-doing the same math in a spreadsheet for FOP tax filing. So I asked Claude to consolidate it. This is the result — and now Claude does the morning check itself.

---

Built by [Charlie Morrison](https://github.com/charlie-morrison). Issues + PRs welcome.
