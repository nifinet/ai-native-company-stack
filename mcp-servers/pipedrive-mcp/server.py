"""Pipedrive MCP server.

Exposes Pipedrive CRM as four MCP tools that any agent (Hermes, Claude Code,
or any other MCP-compatible agent) can call:

    list_deals(status: str = "open", limit: int = 50)
    get_deal(deal_id: int)
    list_contacts(query: str | None = None, limit: int = 50)
    get_contact(contact_id: int)

Auth via API key in PIPEDRIVE_API_KEY environment variable.

Run standalone:
    pip install -r requirements.txt
    export PIPEDRIVE_API_KEY=...
    python server.py

Register with Hermes via `hermes config set` or the dashboard, pointing
to this file as the MCP server command.
"""

from __future__ import annotations

import os
import sys
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP


PIPEDRIVE_API_KEY = os.environ.get("PIPEDRIVE_API_KEY")
PIPEDRIVE_BASE = os.environ.get("PIPEDRIVE_BASE", "https://api.pipedrive.com/v1")

if not PIPEDRIVE_API_KEY:
    print("PIPEDRIVE_API_KEY is not set in the environment.", file=sys.stderr)
    sys.exit(1)


mcp = FastMCP("pipedrive")


def _get(path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    p = dict(params or {})
    p["api_token"] = PIPEDRIVE_API_KEY
    resp = httpx.get(f"{PIPEDRIVE_BASE}{path}", params=p, timeout=20.0)
    resp.raise_for_status()
    return resp.json()


@mcp.tool()
def list_deals(status: str = "open", limit: int = 50) -> list[dict[str, Any]]:
    """List deals in Pipedrive.

    Args:
        status: One of 'open', 'won', 'lost', 'deleted', 'all_not_deleted'.
        limit: Max number of deals to return (1-500).
    """
    limit = max(1, min(500, int(limit)))
    data = _get("/deals", {"status": status, "limit": limit})
    return data.get("data") or []


@mcp.tool()
def get_deal(deal_id: int) -> dict[str, Any]:
    """Fetch a single deal by ID, including custom fields."""
    data = _get(f"/deals/{int(deal_id)}")
    return data.get("data") or {}


@mcp.tool()
def list_contacts(query: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
    """List or search contacts (persons) in Pipedrive.

    Args:
        query: Optional search term matched against name or email.
        limit: Max number of contacts to return (1-500).
    """
    limit = max(1, min(500, int(limit)))
    params: dict[str, Any] = {"limit": limit}
    if query:
        params["term"] = query
        data = _get("/persons/search", params)
        return [item.get("item") or item for item in (data.get("data", {}).get("items") or [])]
    data = _get("/persons", params)
    return data.get("data") or []


@mcp.tool()
def get_contact(contact_id: int) -> dict[str, Any]:
    """Fetch a single contact by ID."""
    data = _get(f"/persons/{int(contact_id)}")
    return data.get("data") or {}


if __name__ == "__main__":
    mcp.run()
