---
name: output-qa-check
description: Final-mile QA check on company outputs before anything leaves the building (a proposal, a post, a customer email, a deck). Validates link integrity, brand voice consistency, asset naming conventions, version sanity, and against any unit-specific banned-words or banned-claims rules. Use when a task moves to "ready for review" status in the project tracker.
metadata:
  author: ai-native-company-stack
  version: "0.1.0"
  cadence: event-triggered
compatibility: Requires read access to the output file (Google Drive, local file, S3, or wherever the asset lives). Project-tracker MCP optional but recommended.
---

# Output QA Check

## When to use this skill

This skill is triggered when a project-tracker task moves to "ready for review" status. The skill performs a last pass before anything leaves the building (a proposal, a post, a customer email, a deck) and posts results as a threaded reply on the task.

## Inputs the skill expects

- A pointer to the output (file path, Drive URL, S3 URL)
- The unit slug
- The output type (blog post, ad creative, video, deck, email, proposal, etc.)

## Steps

1. Load the output.
2. Run the appropriate checks for the output type:

### For text outputs (blog posts, emails, ad copy, decks, proposals):
- Check every external link returns a 200 response. Flag 404s, 301-chains, and any link that lands on a different domain than the visible URL text.
- Compare against the unit's banned-words list and banned-claims list in memory.
- Check brand voice rules: sentence-length cap, banned phrases, banned em dashes if the unit's voice rules forbid them, etc.
- Verify the output name follows the company's naming convention.
- Check version: a v3 output should reference v2 history, not v1.

### For visual outputs (decks, ad creative, video):
- Verify the file naming convention.
- Check that brand colors and logos match the unit's brand guidelines.
- Flag any text that violates the unit's banned-words list.

### For all outputs:
- Check the asset is in the right folder for the unit.
- Check that the project-tracker task has all required fields filled.

3. Produce the QA report.

## Output format

Post a threaded reply on the task with this structure:

```
QA results for [Output name]
Status: [PASS / PASS WITH FLAGS / FAIL]

### Hard failures (block ship)
- [Failure]
(or "none")

### Flags (do not block, but worth fixing)
- [Flag]
(or "none")

### Checks run
- [Check 1]: pass / fail / skipped
- [Check 2]: ...
```

If status is FAIL, do not mark the task as ready to ship. Leave the task in "review" state and post the failures.

If status is PASS, the agent can optionally move the task to "ready to ship" status, depending on the company's preferred handoff pattern.

## Voice

Operational and direct. No softening of failures. "This link is broken" beats "this link may not be working." The point of the skill is to catch what the human reviewer would catch on a slow read.

## Failure modes

- If the output file is not accessible, post a flag and do not return PASS.
- If the banned-words list for the unit is empty in memory, run the link and version checks anyway and note "no banned-words list configured for [unit]" in the flags section.
- If a check is not applicable to the output type (e.g. link checks for a static image), mark it as "skipped" in the checks-run section rather than omitting it. Operators should be able to see what the agent did and did not look at.

## Memory pattern

Two memory layers feed this skill:

1. **Per-unit rules**: banned words, banned claims, brand voice rules, naming conventions, color codes
2. **Company-wide rules**: universal naming patterns, the standard link-check rules, the file-organization conventions

Both are configured at the Hermes memory layer. The skill reads from both and combines them, with per-unit rules taking precedence when they conflict with company-wide rules.

## See also

- `examples/cron-commands.md`: event-trigger configuration for "task status changed to review"
