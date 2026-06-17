---
name: weekly-retro-prep
description: Compiles a retro document for the company's weekly leadership meeting by pulling closed tickets, shipped outputs, missed deadlines, financial-pipeline movement, and any flagged incidents from the past week. Produces a structured retro doc posted to a leadership Slack channel every Friday afternoon. Use to remove the Monday-morning rush of building the retro from scratch.
metadata:
  author: ai-native-company-stack
  version: "0.1.0"
  cadence: weekly
compatibility: Requires a registered project-tracker MCP and CRM MCP following the standard tool contracts (see mcp-servers/_crm-template/ and mcp-servers/notion-projects-mcp/). Optional: a billing or invoicing MCP if revenue movement is part of the retro.
---

# Weekly Retro Prep

## When to use this skill

A Hermes cron job triggers this skill every Friday at 4pm local time. The output is a single retro document posted to the leadership Slack channel for review and editing before the Monday meeting.

## Inputs the skill expects

The skill pulls from four sources:

1. **Project tracker**: tickets closed this week, tickets that slipped past their target close date
2. **CRM**: deals advanced this week, deals stalled, deals lost
3. **Internal Slack**: messages tagged `#incident`, `#flag`, or in a designated `#leadership` channel
4. **Optional billing/invoicing**: invoices sent, payments received, MRR movement if applicable

If a data source is not connected, the skill omits that section rather than fabricating numbers.

## Steps

1. Pull the four sources for the date range Monday 00:00 → Friday 16:00 local.
2. Categorize closed tickets by unit and by category (delivery, ops, ad-hoc).
3. Identify the top three wins and the top three misses of the week. A win is a closed ticket that landed on or before target. A miss is a slipped target, a lost deal, or a flagged incident.
4. Compute simple ratios: tickets closed vs tickets opened, deals moved forward vs deals stalled.
5. Produce the retro doc in the structure below.

## Output format

```
# Weekly Retro: [Week of Mon DD]

## Wins (3)
1. [Win]: [Why it matters]
2. ...
3. ...

## Misses (3)
1. [Miss]: [What slipped or what was lost]
2. ...
3. ...

## Delivery snapshot
- Tickets closed: N (target: M)
- Tickets opened: N
- Net change: +/-N

## Pipeline snapshot
- Deals advanced: N
- Deals stalled (>14 days no movement): N
- Deals lost: N
- New deals created: N

## Incidents and flags
- [Date] [Channel] [One-line summary]
(or "no incidents this week")

## Questions for the leadership meeting
- 2-3 questions the team should answer on Monday. These are NOT the agent's
  opinions. They are derived from the data: if delivery slipped on one
  unit, the question is "what is going on with [unit]?"

## What the agent does not know
- [Any source that was unreachable or partial]
- [Any obvious gap in the data]
```

## Voice

Operational. Factual. The agent does NOT recommend strategy. It surfaces patterns and surfaces questions.

## Failure modes

- If the project tracker or CRM is unreachable, mark the affected section as "data unavailable" and continue. Do not infer numbers from incomplete data.
- If the week was unusually quiet (e.g. a holiday week), produce a shortened retro and note the context at the top.

## Memory pattern

After the leadership meeting, the human-edited final retro should be saved back into the agent's memory. This allows the skill to learn: which kinds of "misses" the leadership team didn't consider misses, which kinds of questions they always reframe, which sections they always cut. After several weeks, the auto-draft increasingly matches the final.

## See also

- `examples/cron-commands.md`: Friday 4pm scheduling command
