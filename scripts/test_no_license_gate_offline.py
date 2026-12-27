"""Offline test: every tool answers without a license key (0.2.2 removed the paid tier).

Also checks that a leftover INDIE_FOUNDER_MCP_LICENSE_KEY changes nothing and
that no tool reaches the network when no adapter is configured.
"""

from __future__ import annotations

import asyncio
import os
import sys
from typing import Any
from unittest.mock import patch

import httpx

sys.path.insert(0, "src")

from indie_founder_mcp import server  # noqa: E402


def _fn(tool: Any) -> Any:
    return getattr(tool, "fn", tool)


CALLS = {
    "summary_mrr": {},
    "recent_orders": {},
    "health": {},
    "top_customers": {},
    "refund_signal": {},
    "export_csv_for_tax": {"year": 2026, "quarter": 2},
}


async def main() -> None:
    def no_network(*_a: Any, **_k: Any) -> None:
        raise AssertionError("network call without a configured store")

    listed = {t.name for t in await server.mcp.list_tools()}
    assert listed == set(CALLS), f"tool list drifted: {sorted(listed)}"
    for leftover in (None, "old-key"):
        os.environ.pop("INDIE_FOUNDER_MCP_LICENSE_KEY", None)
        if leftover:
            os.environ["INDIE_FOUNDER_MCP_LICENSE_KEY"] = leftover
        with patch.object(httpx.AsyncClient, "send", no_network):
            for name, kwargs in CALLS.items():
                result = await _fn(getattr(server, name))(**kwargs)
                assert "license" not in str(result).lower(), f"{name}: {result}"
                if name != "health":
                    assert result["status"] == "no_adapters", f"{name}: {result}"
        print(f"  PASS  6 tools, leftover key = {leftover!r}")
    try:
        await _fn(server.export_csv_for_tax)(year=2026, quarter=5)
    except ValueError:
        print("  PASS  quarter=5 raises ValueError")
    else:
        raise AssertionError("quarter=5 should raise ValueError")


if __name__ == "__main__":
    asyncio.run(main())
