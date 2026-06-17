---
name: content-draft-from-brief
description: Generates rough content drafts from a creative brief committed to the project tracker. Produces three distinct draft directions in your brand voice for the team to choose from and finish. Use when a brief has been finalized in the project tracker and the team needs first drafts ready for editorial review.
metadata:
  author: ai-native-company-stack
  version: "0.1.0"
  cadence: event-triggered
compatibility: Requires the notion-projects MCP server (or equivalent) for reading the brief. Slack delivery via Hermes gateway.
---

# Content Draft from Brief

## When to use this skill

This skill fires when a brief in the project tracker moves to status "ready for drafting" (or whichever status the company uses to signal "the agent should start"). It produces three rough drafts in your brand voice and posts them as a single Slack message thread for the writer assigned to the brief.

## Inputs the skill expects

The skill reads the brief from the project tracker, which should contain at minimum:

- Brief title
- Format (blog post, LinkedIn post, X thread, email, newsletter, etc.)
- Target audience
- Key message
- Mandatory points to include
- Forbidden topics or phrasings
- Word count or length target
- Reference materials (links, attached docs)
- Unit slug (so the agent can look up the right brand voice)

## Steps

1. Read the brief from the project tracker. If any required field is missing, post a "brief is incomplete" message to the writer and stop.
2. Look up the brand voice from the agent's memory namespace for that unit. Pull: tone, sentence length preferences, banned words, signature phrases, recent examples that worked.
3. Produce three distinct draft directions. They should NOT be three variations of the same draft. They should take three different angles on the same key message.
4. Each draft should match the format and length target in the brief.
5. Post the three drafts as a single threaded Slack message. The parent message is a one-line summary; each draft is a reply in the thread.

## Voice

Your brand voice is the controlling input. The skill should not impose a default voice on top.

When the brand voice is genuinely unknown (a new unit, no examples yet), produce drafts in plain professional prose and flag that the voice library is empty.

## Three-direction rule

The three drafts must differ in at least one of these dimensions:

1. **Hook angle**: what surprises the reader in the opening
2. **Thesis framing**: the core argument or claim of the piece
3. **Structural shape**: list-driven vs narrative-driven vs argument-driven

If two of the three drafts are too similar, regenerate one before posting.

## Output format

Slack parent message:

```
Three draft directions for: [Brief title]
Unit: [Unit name]
Format: [Format] | Target: [N] words
```

Each reply in the thread:

```
**Direction [1|2|3]: [one-line angle description]**

[Full draft text]
```

## Failure modes

- If the project tracker is unreachable, retry once. Then post a "could not access brief, please ping the agent again when the tracker is back" message and stop.
- If the brief specifies a forbidden topic that the skill can't navigate (e.g. the key message itself contradicts a banned phrase), flag the contradiction in the parent message and stop. Do not generate drafts the brief itself disallows.
- If the brand voice memory is empty, generate drafts in neutral prose and add a parent-message note: "brand voice library is empty, drafts may not match house style."

## See also

- `examples/cron-commands.md`: event-trigger setup for "brief status changed to ready-for-drafting"
- The `weekly-business-digest` skill explains the per-unit memory pattern this skill relies on
