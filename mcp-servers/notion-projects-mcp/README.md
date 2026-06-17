# Notion Projects MCP

A minimal MCP server exposing a Notion projects + tasks workspace as four tools.

## Tools

- `list_projects(filter_status)`: list projects, optionally filtered by status
- `get_project(project_id)`: fetch a single project page
- `list_tasks_for_project(project_id, status)`: list tasks under a project, optionally filtered by status
- `recent_updates(project_id, since_iso)`: return tasks edited since an ISO timestamp

## Setup

```bash
cd mcp-servers/notion-projects-mcp
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export NOTION_TOKEN=secret_...
export NOTION_PROJECTS_DB_ID=...
export NOTION_TASKS_DB_ID=...

python server.py
```

You need a Notion internal integration with read access to both databases. Get the integration token at
[notion.so/my-integrations](https://www.notion.so/my-integrations) and share each database with the integration.

## Expected schema

This server assumes a simple schema:

**Projects database** has at minimum:
- `Name` (title)
- `Status` (select), e.g. Active, On Hold, Closed
- `Unit` (relation or text)

**Tasks database** has at minimum:
- `Name` (title)
- `Project` (relation to the Projects database)
- `Status` (status property): e.g. To do, In progress, Review, Done
- `Assignee` (people)
- `Due` (date)

Adjust the property names in `server.py` if your schema differs.

## Register with Hermes

Add this MCP server to your Hermes config alongside your CRM MCP (Pipedrive-MCP
from this repo, or whichever CRM server you built from `../_crm-template/`).
Once both are registered, all six skills in this repo can call both servers'
tools.
