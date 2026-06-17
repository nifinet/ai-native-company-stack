---
name: morning-radar
description: Daily monitoring digest covering mentions of the company, mentions of key units, competitor moves, and in-market buying signals across X, LinkedIn, Reddit, Hacker News, and the public web. Produces a single ranked digest posted to a Slack radar channel each morning. Use when the team needs one place to check first thing before deciding which conversations to enter.
metadata:
  author: ai-native-company-stack
  version: "0.1.0"
  cadence: daily
compatibility: Requires web search and platform-specific tools. Optional: a tracked-keywords list in agent memory.
---

# Morning Radar

## When to use this skill

A Hermes cron job triggers this skill once per day (default: 9am local time). The skill produces one consolidated digest that surfaces only what matters today, in priority order.

## Inputs the skill expects

The agent maintains a tracked-keywords list in its memory layer. The list has four categories:

1. **Company self-mentions**: company name, founder handles, product names
2. **Unit mentions**: unit names, unit product names, key account names (one entry per active unit you want tracked)
3. **Competitor watch**: competitor names, competitor product launches, competitor leadership and key hires
4. **Buying signals**: funding rounds, hiring spree, or phrases that suggest someone is in-market for what the company sells

The list is populated via the Hermes memory provider (e.g. `hermes memory setup` with whichever backend is configured) and updated as the company's focus shifts.

## Steps

1. Pull mentions from the last 24 hours for each tracked keyword across all platforms.
2. De-duplicate. The same story posted to multiple platforms counts once.
3. Rank by signal weight:
   - **Tier 1**: buying signals (someone explicitly in-market for what the company sells)
   - **Tier 2**: unit mentions worth amplifying or replying to
   - **Tier 3**: competitor moves the team should know about
   - **Tier 4**: company self-mentions
4. Produce the digest with all four tiers, in order. Skip tiers that are empty.
5. For each item, include: the original post or link, a one-sentence summary of why it ranked here, and a suggested move (reply, amplify, monitor, ignore).
6. Post the digest to the configured radar channel.

## Output format

```
## Today's Radar: [Date]

### Tier 1: Buying signals (N items)
- [Source] [Author]: "first 80 chars of post..." → [Link]
  Why: [one-line reason]
  Suggested move: [reply / DM / monitor]

### Tier 2: Unit mentions (N items)
- ...

### Tier 3: Competitor watch (N items)
- ...

### Tier 4: Self-mentions (N items)
- ...
```

## Voice

Operational. No commentary about what this means for the company in general. The digest exists so the team can decide. The agent's job is surfacing, not interpreting.

## Failure modes

- If a specific platform is unreachable, run the others and add a one-line note at the top: "[platform] was unreachable today, results are partial."
- If zero items surface across all tiers, post a one-line "no notable signal in the last 24 hours" message rather than a blank digest. Silence is a worse signal than confirmation that the agent ran.

## Cooldown protection

The agent should suppress mentions it has already surfaced in the last 7 days, unless the engagement on the original post has grown by more than 3x. This prevents the digest from re-surfacing the same viral post every morning.

## See also

- `examples/cron-commands.md`: daily 9am scheduling command
