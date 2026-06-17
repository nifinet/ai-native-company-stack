"""Generic CRM MCP server template.

Adapt this file to whichever CRM your company runs: HubSpot, Salesforce, Close,
Folk, Attio, Pipedrive, ActiveCampaign, Copper, Zoho, or anything else with an
HTTP API.

The four tools below are the contract every skill in this repo expects.
Skills look up tools by these standard names. They do NOT reference your
vendor's name. That means you can swap CRMs without touching any skill.

    list_deals(status, limit)
    get_deal(deal_id)
    list_contacts(query, limit)
    get_contact(contact_id)

## How to adapt

1. Copy this folder:  cp -r _crm-template my-crm-mcp
2. Rename the env var (e.g. CRM_API_KEY -> HUBSPOT_API_KEY)
3. Set API_BASE to your CRM's API URL
4. Rename FastMCP("crm") to FastMCP("<your-crm>")
5. Replace the auth pattern in `_call` with your CRM's pattern
6. Fill in the four endpoint stubs
7. Test locally:  python server.py
8. Register with Hermes via `hermes config set` or the dashboard

A complete worked example for Pipedrive lives at `../pipedrive-mcp/`.
"""

from __future__ import annotations

import os
import sys
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP


# CHANGEME: rename env var to match your CRM (HUBSPOT_API_KEY, CLOSE_API_KEY, etc.)
API_KEY = os.environ.get("CRM_API_KEY")

# CHANGEME: set your CRM's API base URL
API_BASE = os.environ.get("CRM_API_BASE", "")


if not API_KEY or not API_BASE:
    print("CRM_API_KEY and CRM_API_BASE must both be set.", file=sys.stderr)
    sys.exit(1)


# CHANGEME: rename "crm" to your CRM's slug (FastMCP("hubspot"), etc.)
mcp = FastMCP("crm")


def _call(method: str, path: str, **kwargs: Any) -> dict[str, Any]:
    """Authenticated request against your CRM's REST API.

    CHANGEME: swap in your CRM's auth pattern. Three common shapes:

    1. API key in query param (Pipedrive, Close v1):
           params = kwargs.setdefault("params", {})
           params["api_token"] = API_KEY

    2. Bearer token in Authorization header (HubSpot Private Apps,
       Salesforce OAuth, Attio, Folk, most modern CRMs):
           kwargs.setdefault("headers", {})["Authorization"] = f"Bearer {API_KEY}"

    3. Basic auth (ActiveCampaign legacy, some others):
           kwargs["auth"] = (API_KEY, "")
    """
    # Default to bearer-token auth. Replace if your CRM uses something else.
    headers = kwargs.setdefault("headers", {})
    headers["Authorization"] = f"Bearer {API_KEY}"

    resp = httpx.request(method, f"{API_BASE}{path}", timeout=20.0, **kwargs)
    resp.raise_for_status()
    return resp.json()


@mcp.tool()
def list_deals(status: str = "open", limit: int = 50) -> list[dict[str, Any]]:
    """List deals filtered by status.

    Args:
        status: Status filter. Most CRMs accept some flavor of
            'open' / 'won' / 'lost' / 'all'. Translate to your CRM's vocab
            inside this function. If your CRM calls them Opportunities
            (Salesforce) or Leads (Close) or Items (Folk), keep the tool
            name `list_deals` and translate internally.
        limit: Max number of results.
    """
    # CHANGEME: replace with your CRM's deals-list endpoint
    # Example (Pipedrive):
    #     data = _call("GET", "/deals", params={"status": status, "limit": limit})
    #     return data.get("data") or []
    return []


@mcp.tool()
def get_deal(deal_id: int) -> dict[str, Any]:
    """Fetch a single deal by ID, including any custom fields."""
    # CHANGEME: replace with your CRM's single-deal endpoint
    # Example (Pipedrive):
    #     data = _call("GET", f"/deals/{deal_id}")
    #     return data.get("data") or {}
    return {}


@mcp.tool()
def list_contacts(query: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
    """List or search contacts.

    Args:
        query: Optional search term (matches name or email in most CRMs).
        limit: Max number of results.
    """
    # CHANGEME: replace with your CRM's contact-list / contact-search endpoint
    # Example (Pipedrive):
    #     if query:
    #         data = _call("GET", "/persons/search", params={"term": query, "limit": limit})
    #         return [item.get("item") or item for item in (data.get("data", {}).get("items") or [])]
    #     data = _call("GET", "/persons", params={"limit": limit})
    #     return data.get("data") or []
    return []


@mcp.tool()
def get_contact(contact_id: int) -> dict[str, Any]:
    """Fetch a single contact by ID."""
    # CHANGEME: replace with your CRM's single-contact endpoint
    # Example (Pipedrive):
    #     data = _call("GET", f"/persons/{contact_id}")
    #     return data.get("data") or {}
    return {}


if __name__ == "__main__":
    mcp.run()
