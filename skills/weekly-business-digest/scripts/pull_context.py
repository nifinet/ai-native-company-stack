"""Helper script for the weekly-business-digest skill.

Pulls last-7-days context for a single unit from the three input sources
(project tracker, CRM, the unit's Slack channel) and returns a normalized
JSON dict for the skill to synthesize from.

Designed to be called by the agent as part of the skill execution, or run
standalone for debugging from inside Claude Code:

    python scripts/pull_context.py --unit growth_team
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


def load_unit(slug: str) -> dict:
    """Load a single unit's record from units.yml."""
    try:
        import yaml  # type: ignore
    except ImportError:
        print("PyYAML is required. Install: pip install pyyaml", file=sys.stderr)
        sys.exit(1)

    candidates = [
        Path(__file__).resolve().parent.parent.parent.parent / "examples" / "units.yml",
        Path(__file__).resolve().parent.parent.parent.parent / "units.yml",
    ]
    for path in candidates:
        if path.exists():
            with path.open() as f:
                doc = yaml.safe_load(f)
            for unit in doc.get("units", []):
                if unit.get("slug") == slug:
                    return unit
            print(f"Unit {slug} not found in {path}", file=sys.stderr)
            sys.exit(1)

    print("No units.yml found. Copy examples/units.yml.example to units.yml.", file=sys.stderr)
    sys.exit(1)


def fetch_project_updates(unit: dict, since: datetime) -> list[dict]:
    """Pull recent project tracker updates.

    Calls whichever project-tracker MCP is registered with Hermes. Vendor-
    agnostic: works with notion-projects-mcp, a Linear MCP, an Airtable MCP,
    or any server that follows the four-tool project-tracker contract.
    """
    # Placeholder: real implementation calls the MCP tool, e.g.:
    #   tool("project-tracker.recent_updates",
    #        project_id=unit["project_tracker_id"],
    #        since_iso=since.isoformat())
    return []


def fetch_crm_activity(unit: dict, since: datetime) -> list[dict]:
    """Pull recent CRM activity (deals updated, contacts added, notes logged).

    Calls the registered CRM MCP using the standard four-tool contract.
    Vendor-agnostic: the same call works whether the operator registered
    pipedrive-mcp, hubspot-mcp, salesforce-mcp, or any other CRM server.
    """
    # Placeholder: real implementation calls the MCP tool, e.g.:
    #   tool("crm.list_deals", status="all", limit=200)
    #   The "crm" namespace matches whichever FastMCP slug your CRM server uses;
    #   pipedrive-mcp uses "pipedrive", hubspot-mcp would use "hubspot", etc.
    #   `unit["crm_org_id"]` (set in units.yml) carries the per-unit ID
    #   your CRM uses for filtering.
    return []


def fetch_slack_messages(unit: dict, since: datetime) -> list[dict]:
    """Pull Slack messages from the unit's channel."""
    # Placeholder: real implementation uses the Slack gateway already
    # configured at the Hermes level. The agent calls the gateway via:
    #   tool("slack.channel_history", channel=unit["slack_channel"], since=since.isoformat())
    return []


def main() -> None:
    parser = argparse.ArgumentParser(description="Pull last-7-days context for one unit.")
    parser.add_argument("--unit", required=True, help="Unit slug (matches units.yml)")
    parser.add_argument("--days", type=int, default=7, help="Lookback window in days")
    args = parser.parse_args()

    unit = load_unit(args.unit)
    since = datetime.now(timezone.utc) - timedelta(days=args.days)

    context = {
        "unit": {
            "slug": unit["slug"],
            "name": unit["name"],
            "owner": unit.get("owner"),
            "slack_channel": unit.get("slack_channel"),
        },
        "window": {
            "since": since.isoformat(),
            "until": datetime.now(timezone.utc).isoformat(),
        },
        "project_updates": fetch_project_updates(unit, since),
        "crm_activity": fetch_crm_activity(unit, since),
        "slack_messages": fetch_slack_messages(unit, since),
    }

    json.dump(context, sys.stdout, indent=2, default=str)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
