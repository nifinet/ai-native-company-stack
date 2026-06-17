---
name: weekly-business-digest
description: Drafts a per-unit weekly status note from project tracker activity, CRM activity, and the unit's Slack channel. Produces one 200-word plain-prose note per active unit and posts each to the unit's Slack channel with the unit name as the message header. Flags missed deadlines, stalled deals, and incidents at the top of each note. Use this when the operator needs Monday-morning status briefings ready before the team starts work.
metadata:
  author: ai-native-company-stack
  version: "0.1.0"
  cadence: weekly
compatibility: Requires MCP servers for the project tracker and CRM (see mcp-servers/_crm-template/ for the generic CRM pattern; pipedrive-mcp/ and notion-projects-mcp/ are worked examples). Slack delivery requires a configured Hermes gateway.
---

# Weekly Business Digest

## When to use this skill

A Hermes cron job triggers this skill on a recurring schedule (default: Monday at 7am local time). The skill produces one status note per active unit and posts each to that unit's Slack channel for the owner to edit and act on.

A unit is a team, an account, or a product line: whatever slice of the company you want one weekly note about.

## Inputs the skill expects

The skill reads from three sources, each via a registered MCP server or built-in tool:

1. **Project tracker**: last 7 days of activity per unit (whichever project-tracker MCP is registered; `notion-projects` is the worked example in this repo)
2. **CRM**: last 7 days of deal and contact activity (whichever CRM MCP is registered; calls the standard tools `list_deals`, `get_deal`, `list_contacts`, `get_contact`)
3. **Unit Slack channel**: last 7 days of messages in the unit's channel

The units list lives at `examples/units.yml` (relative to this repo root) and contains one entry per active unit with `name`, `slack_channel`, `owner`, and any additional facts the agent should remember.

## Steps

1. Load the units list. Iterate over units where `status: active`.
2. For each unit, pull the three input sources for the last 7 days.
3. Synthesize a status note in plain prose (no bullet lists). Target 180-220 words.
4. Open the note with the unit name as a level-2 heading.
5. If anything red surfaced this week (a missed deadline, a stalled deal, an incident, a churned account), open the note with a one-line red flag before any other content.
6. Use the owner's name in the body when referring to upcoming actions.
7. Post each note to the unit's Slack channel as a separate message.

## Voice

- Plain prose. Connective sentences with cause and effect.
- No emoji.
- No bullet lists inside the note body. Bullets read as raw data dumps.
- Past-tense for what happened, present-tense for what is now true, no forward-looking promises.

## Memory pattern

This skill is designed to be paired with a per-unit memory namespace. Each unit gets a memory namespace named `unit.<slug>` that accumulates over time:

- The unit's positioning and voice rules
- The owner's name and preferences
- Off-limits topics
- Patterns the owner always rewrites (the agent should learn to produce those sections last so the rewrite is easier)

Memory namespaces are configured at the Hermes level via `hermes memory setup`. The specific facts you load into each namespace are added through the memory provider's CLI or via the Hermes dashboard.

## Output format

```
## Growth Team

[Red flag line if present]

[200-word status note in plain prose. Refers to the owner by first name.
Past-tense for events. Present-tense for current state. No forward-looking
commitments unless they are already documented in the project tracker.]
```

## Failure modes

- If the project tracker MCP is unreachable, fall back to a stub note that says "project tracker unavailable this week, status note skipped" and continue with the next unit.
- If the CRM MCP is unreachable, produce the note from the other two sources and note "CRM data unavailable" at the bottom.
- If a unit has zero activity across all three sources for the week, post a one-line note saying "no activity logged this week for [unit]" rather than fabricating content.

## See also

- `scripts/pull_context.py`: helper script for pulling and normalizing the three input sources
- `examples/units.yml.example`: example units list format
- `examples/cron-commands.md`: exact `hermes cron create` command for scheduling this skill
