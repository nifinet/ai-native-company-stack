# Pipedrive MCP

A complete worked example of the [CRM MCP contract](../_crm-template/README.md). If your company runs Pipedrive, use this server directly. If you run a different CRM (HubSpot, Salesforce, Close, Folk, Attio, ActiveCampaign, etc.), start from `../_crm-template/` instead and adapt.

Exposes Pipedrive CRM as the four standard CRM tools every skill in this repo expects.

## Tools

- `list_deals(status, limit)`: list deals filtered by status
- `get_deal(deal_id)`: fetch one deal with custom fields
- `list_contacts(query, limit)`: list or search contacts
- `get_contact(contact_id)`: fetch one contact

## Setup

```bash
cd mcp-servers/pipedrive-mcp
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export PIPEDRIVE_API_KEY=your-api-key-here
python server.py
```

## Register with Hermes

Add this MCP server to your Hermes config via the dashboard or CLI. The
recommended pattern is to wrap the python command in a small launcher
script and reference it from `hermes config set` (consult the current
Hermes docs for the exact field name, as the schema has changed across
versions).

Once registered, all six skills in this repo can call the four tools
above without any additional wiring.

## Extending

To add a new tool, add a method decorated with `@mcp.tool()` and a
docstring. The docstring becomes the tool's description as far as agents
are concerned, so write it clearly.

```python
@mcp.tool()
def list_activities(deal_id: int, limit: int = 20) -> list[dict]:
    """List activities (calls, meetings, emails) for a deal."""
    ...
```
