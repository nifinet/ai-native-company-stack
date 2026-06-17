# MCP Servers

Two patterns of MCP server live in this folder:

| Pattern | Folder prefix | Purpose |
|---|---|---|
| **Template** | `_` underscore | Clean skeleton. Adapt to whichever toolkit your company runs. |
| **Worked example** | no prefix | Runnable code against a specific vendor. Reference + drop-in if you happen to run that vendor. |

Current contents:

```
mcp-servers/
├── _crm-template/         # adapt to any CRM (HubSpot, Salesforce, Close, etc.)
├── pipedrive-mcp/         # worked example: Pipedrive
└── notion-projects-mcp/   # worked example: Notion projects + tasks
```

If your company runs Pipedrive or Notion, use the worked example directly. If you run a different CRM (HubSpot, Salesforce, Close, Folk, Attio, ActiveCampaign, Copper, Zoho) or a different project tracker (Linear, Airtable, Asana, ClickUp, monday.com, Jira), copy the relevant template and adapt.

## Why this is structured around contracts, not vendors

The six skills in `../skills/` call MCP tools by their standard names. They never reference a vendor:

**CRM contract** (used by `weekly-business-digest`, `lead-enrichment-brief`, `weekly-retro-prep`):
- `list_deals(status, limit)`
- `get_deal(deal_id)`
- `list_contacts(query, limit)`
- `get_contact(contact_id)`

**Project tracker contract** (used by `weekly-business-digest`, `content-draft-from-brief`, `output-qa-check`, `weekly-retro-prep`):
- `list_projects(filter_status)`
- `get_project(project_id)`
- `list_tasks_for_project(project_id, status)`
- `recent_updates(project_id, since_iso)`

When you adapt a template, keep these tool names exactly. Translate your vendor's vocabulary inside the implementation (Salesforce calls deals "Opportunities," Folk calls them "Items," Linear calls projects "Projects" but tasks "Issues," and so on).

## Adding a new server

```bash
cp -r _crm-template hubspot-mcp
cd hubspot-mcp
# Edit server.py: rename env var, set API_BASE, swap auth, fill endpoints
# Edit README.md and requirements.txt to match
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python server.py     # test locally
# Register with Hermes via `hermes config set` or `hermes dashboard`
```

Once the new server is registered, every skill that depends on the CRM contract calls the new tools automatically. No skill edits required.

## A note on running multiple CRMs

Some companies run different CRMs for different units (a central CRM plus a separate one a specific account or product line uses). Register multiple CRM servers with different slugs (`internal-crm`, `northwind-crm`) and route in your skill body, or use one server that abstracts both behind the standard tool names. Either pattern keeps the skills clean.
