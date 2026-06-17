"""Notion projects MCP server.

Exposes a Notion projects/tasks workspace as four MCP tools:

    list_projects(filter_status: str | None = None)
    get_project(project_id: str)
    list_tasks_for_project(project_id: str, status: str | None = None)
    recent_updates(project_id: str, since_iso: str)

Auth via NOTION_TOKEN environment variable (an integration token with
read access to the projects database).

Configuration is via these env vars:

    NOTION_TOKEN              integration token, required
    NOTION_PROJECTS_DB_ID     database ID for the projects database
    NOTION_TASKS_DB_ID        database ID for the tasks database

Run standalone:
    pip install -r requirements.txt
    export NOTION_TOKEN=secret_...
    export NOTION_PROJECTS_DB_ID=...
    export NOTION_TASKS_DB_ID=...
    python server.py
"""

from __future__ import annotations

import os
import sys
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP


NOTION_TOKEN = os.environ.get("NOTION_TOKEN")
NOTION_PROJECTS_DB_ID = os.environ.get("NOTION_PROJECTS_DB_ID")
NOTION_TASKS_DB_ID = os.environ.get("NOTION_TASKS_DB_ID")
NOTION_API_BASE = "https://api.notion.com/v1"
NOTION_VERSION = "2022-06-28"


if not NOTION_TOKEN or not NOTION_PROJECTS_DB_ID or not NOTION_TASKS_DB_ID:
    print(
        "NOTION_TOKEN, NOTION_PROJECTS_DB_ID, and NOTION_TASKS_DB_ID must all be set.",
        file=sys.stderr,
    )
    sys.exit(1)


mcp = FastMCP("notion-projects")


def _headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json",
    }


def _query_db(db_id: str, body: dict[str, Any]) -> list[dict[str, Any]]:
    resp = httpx.post(
        f"{NOTION_API_BASE}/databases/{db_id}/query",
        headers=_headers(),
        json=body,
        timeout=20.0,
    )
    resp.raise_for_status()
    return resp.json().get("results") or []


def _get_page(page_id: str) -> dict[str, Any]:
    resp = httpx.get(
        f"{NOTION_API_BASE}/pages/{page_id}",
        headers=_headers(),
        timeout=20.0,
    )
    resp.raise_for_status()
    return resp.json()


@mcp.tool()
def list_projects(filter_status: str | None = None) -> list[dict[str, Any]]:
    """List projects from the Notion projects database.

    Args:
        filter_status: If provided, only return projects whose Status property
            matches this value (e.g. 'Active', 'On Hold', 'Closed').
    """
    body: dict[str, Any] = {"page_size": 100}
    if filter_status:
        body["filter"] = {
            "property": "Status",
            "select": {"equals": filter_status},
        }
    return _query_db(NOTION_PROJECTS_DB_ID, body)


@mcp.tool()
def get_project(project_id: str) -> dict[str, Any]:
    """Fetch a single project page by ID."""
    return _get_page(project_id)


@mcp.tool()
def list_tasks_for_project(project_id: str, status: str | None = None) -> list[dict[str, Any]]:
    """List tasks linked to a project.

    Args:
        project_id: The Notion page ID of the project.
        status: Optional status filter (e.g. 'In progress', 'Review', 'Done').
    """
    filters: list[dict[str, Any]] = [
        {"property": "Project", "relation": {"contains": project_id}},
    ]
    if status:
        filters.append({"property": "Status", "status": {"equals": status}})

    body: dict[str, Any] = {
        "page_size": 100,
        "filter": {"and": filters} if len(filters) > 1 else filters[0],
    }
    return _query_db(NOTION_TASKS_DB_ID, body)


@mcp.tool()
def recent_updates(project_id: str, since_iso: str) -> list[dict[str, Any]]:
    """Return tasks for a project edited since the given ISO timestamp.

    Args:
        project_id: The Notion page ID of the project.
        since_iso: ISO 8601 timestamp, e.g. '2026-05-06T00:00:00Z'.
    """
    body: dict[str, Any] = {
        "page_size": 100,
        "filter": {
            "and": [
                {"property": "Project", "relation": {"contains": project_id}},
                {"timestamp": "last_edited_time", "last_edited_time": {"on_or_after": since_iso}},
            ]
        },
        "sorts": [{"timestamp": "last_edited_time", "direction": "descending"}],
    }
    return _query_db(NOTION_TASKS_DB_ID, body)


if __name__ == "__main__":
    mcp.run()
