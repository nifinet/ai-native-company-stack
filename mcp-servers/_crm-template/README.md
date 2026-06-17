# CRM MCP Template

Generic skeleton for building an MCP server against any CRM. Copy this folder, plug in your CRM's auth and endpoints, and every skill in the repo can call it without modification.

## Why this is generic

The skills in this repo call CRM tools by their standard names: `list_deals`, `get_deal`, `list_contacts`, `get_contact`. They do not reference Pipedrive, HubSpot, Salesforce, or any specific vendor. The mapping from "standard tool name" to "your CRM's vocabulary and endpoints" lives inside this MCP server.

That means swapping CRMs (or running multiple CRMs across multiple units) does not require touching any skill. Build a new MCP server, register it, and the skills work.

## Adapt it

```bash
cp -r _crm-template hubspot-mcp     # or salesforce-mcp, close-mcp, etc.
cd hubspot-mcp
```

Then edit `server.py`:

1. Rename the env var (`CRM_API_KEY` → e.g. `HUBSPOT_API_KEY`)
2. Set `API_BASE` to your CRM's API URL (e.g. `https://api.hubapi.com`)
3. Rename `FastMCP("crm")` to `FastMCP("hubspot")` (or your slug)
4. Swap the auth pattern in `_call()` to match your CRM (bearer token, API key query param, OAuth, or basic auth)
5. Replace the four endpoint placeholders with real calls

Test locally before registering:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export HUBSPOT_API_KEY=...
export CRM_API_BASE=https://api.hubapi.com
python server.py
```

Then register with Hermes via `hermes config set` or the dashboard.

## The four-tool contract

Every skill in this repo that touches the CRM uses exactly these tools:

| Tool | Purpose |
|---|---|
| `list_deals(status, limit)` | List deals filtered by status |
| `get_deal(deal_id)` | Fetch one deal with custom fields |
| `list_contacts(query, limit)` | List or search contacts |
| `get_contact(contact_id)` | Fetch one contact |

If your CRM uses different vocabulary (Salesforce = Opportunities, Folk = Items, Close = Leads), keep the tool names from this template. Translate the vocab inside the implementation. The skills look up tools by name; the contract is the name, not the vendor.

## Common CRM API docs

| CRM | API docs | Auth pattern |
|---|---|---|
| HubSpot | https://developers.hubspot.com/docs/api/crm/contacts | Bearer (Private App token) |
| Salesforce | https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/api_rest/ | OAuth bearer |
| Close | https://developer.close.com/ | Bearer (API key) |
| Folk | https://developer.folk.app/ | Bearer |
| Attio | https://developers.attio.com/ | Bearer |
| Pipedrive | https://developers.pipedrive.com/docs/api/v1 | API key in `api_token` query param |
| ActiveCampaign | https://developers.activecampaign.com/reference/overview | API key in `Api-Token` header |
| Copper | https://developer.copper.com/ | API key + email in headers |
| Zoho CRM | https://www.zoho.com/crm/developer/docs/api/ | OAuth bearer |

## Worked example

A fully implemented version against Pipedrive lives at `../pipedrive-mcp/`. Read that file alongside this template if you want to see what a finished server looks like before adapting your own.
