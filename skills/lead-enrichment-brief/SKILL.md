---
name: lead-enrichment-brief
description: Builds a one-page brief on a newly arrived inbound lead by pulling public information about the lead and the company, cross-referencing with your CRM history, and producing a structured brief the deal owner can read in under two minutes before the first sales call. Use this when a lead is created in the CRM, a webhook fires, or the operator pastes a lead's name and company URL into a chat with the agent.
metadata:
  author: ai-native-company-stack
  version: "0.1.0"
  cadence: event-triggered
compatibility: Requires web search and page extraction tools (built-in to Hermes). CRM lookup requires any registered CRM MCP server following the four-tool contract (see mcp-servers/_crm-template/).
---

# Lead Enrichment Brief

## When to use this skill

This skill is triggered when a new lead is added to the CRM (event-based) or when the operator explicitly asks the agent to enrich a lead. Output is a one-page brief delivered to the deal owner, typically as a Slack DM.

## Inputs the skill expects

- Lead name and email
- Company name and URL
- Source (where the lead came from, if known)
- Any free-text the lead provided (contact form, intro email, etc.)

If the trigger is the CRM event, all of this is in the event payload. If the operator runs the skill manually, the agent should ask for whatever is missing.

## Steps

1. Search for the lead's name + company on the public web. Pull their LinkedIn, X profile, and any recent press or company-page mentions.
2. Visit the company URL. Extract: stated product, ICP, recent product announcements, team size signals, funding stage.
3. Search the CRM for prior touches with this lead, this company, or anyone at the same domain. Note any prior deals (won, lost, on hold).
4. Cross-reference the lead's stated source with the company's lead-source quality history (e.g. inbound from a specific channel converts at X rate, podcast leads need an extra warm-up step, etc.). Use the company's memory for this.
5. Produce the brief.

## Output format

Use this exact structure. Skip a section if there is no signal worth reporting.

```
# Lead Brief: [Name] at [Company]

## TL;DR
One sentence on who this is, why they reached out, and the likely fit (1-5).

## About them
2-3 sentences on role, background, what they have been working on recently.

## About the company
2-3 sentences on what the company does, stage, team size signals, recent moves.

## Prior touches
- [Date] [Type] [Outcome]
(or "no prior touches" if the CRM is clean)

## Why now (best guess)
One paragraph on what is likely driving the inquiry right now. Anchor in
specifics: a recent hire, a product launch, a public hiring spree, a content
trail. Avoid hand-wavy "looking to scale" framings.

## Suggested opening for the first call
2-3 sentences the deal owner can use to open the call. Specific. References
something the brief surfaced.

## Risk flags
Anything that suggests this lead is not a good fit, has been a poor fit in the
past, or has competitive entanglement. Skip if nothing to flag.
```

## Voice

- Direct. No "interestingly" or "notably."
- Specific. Names, dates, and numbers when available.
- Honest about confidence. "Probably" and "likely" are fine. "Definitely" without evidence is not.

## Memory pattern

The agent should consult two memory layers:

1. **Lead-source memory**: what the company knows about leads from this specific source (inbound channel, referral partner, ad campaign)
2. **Anti-pattern memory**: past leads from this company, this domain, or this archetype that turned into bad fits

Both are configured at the Hermes memory layer. Load them per-engagement so the brief takes a learned view, not just a public-web view.

## Failure modes

- If the lead has no discoverable web presence, produce the brief from CRM and source data alone and note "limited public footprint" in the TL;DR.
- If the company URL fails to load, do not retry indefinitely. Move on with the data available and note the gap.
- If the brief identifies a hard risk flag (prior bad-fit pattern, competitor relationship), open the TL;DR with the flag rather than burying it.

## See also

- `scripts/enrich.py`: helper for pulling public-web context
- `examples/cron-commands.md`: example event-trigger configuration if you want this skill to fire on a CRM webhook
