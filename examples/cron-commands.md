# Cron Commands

The exact `hermes cron create` commands to wire each skill to a schedule or event.

Hermes cron jobs are created from a natural-language prompt and optionally attach one or more skills via repeated `--skill` flags. See `hermes cron create --help` and the [Hermes cron docs](https://hermes-agent.nousresearch.com/docs/) for the full reference.

For event-triggered skills (lead-enrichment-brief, content-draft-from-brief, output-qa-check), Hermes does not currently expose a `cron`-style trigger for arbitrary webhooks. The pattern is either (a) run the skill from a Slack slash command that the team triggers manually after the event, or (b) set up an external webhook receiver that calls `hermes chat -s <skill> -q "<prompt>"` programmatically. Both patterns are documented below.

---

## 1. weekly-business-digest (cron)

Schedule: Monday 7am local.

```bash
hermes cron create \
  --skill weekly-business-digest \
  "Every Monday at 7am, run the weekly-business-digest skill. \
   Iterate over all units in the project's units.yml whose status is 'active'. \
   For each unit, produce one 200-word status note and post it to that unit's \
   configured Slack channel."
```

---

## 2. morning-radar (cron)

Schedule: every day at 9am local.

```bash
hermes cron create \
  --skill morning-radar \
  "Every day at 9am, run the morning-radar skill. \
   Pull mentions from the last 24 hours across all tracked keywords. \
   Rank by tier (buying signals, unit mentions, competitor moves, self-mentions). \
   Post the consolidated digest to #radar."
```

---

## 3. weekly-retro-prep (cron)

Schedule: Friday 4pm local.

```bash
hermes cron create \
  --skill weekly-retro-prep \
  "Every Friday at 4pm, run the weekly-retro-prep skill. \
   Pull this week's project tracker, CRM, and incident data. \
   Produce the retro document with wins, misses, snapshots, and \
   questions for the leadership meeting. Post to #leadership."
```

---

## 4. lead-enrichment-brief (event-triggered)

This skill fires when a new lead is created in the CRM. Hermes does not expose a built-in webhook receiver as of v0.13. Two recommended patterns:

### Pattern A: external webhook → hermes chat (recommended)

Set up a small webhook receiver (Cloudflare Worker, Vercel function, Lambda, or a one-file Python server). When the CRM fires a new-lead webhook, the receiver calls:

```bash
hermes chat \
  --skill lead-enrichment-brief \
  --query "Enrich this lead and post the brief as a Slack DM to the deal owner. \
           Lead: {name}, email: {email}, company: {company}, company URL: {url}, \
           source: {source}, free-text: {free_text}"
```

### Pattern B: Slack slash command

Configure `hermes slack manifest --write` and add a slash command, e.g. `/enrich-lead`, that the team types after pasting the lead's details. The skill runs interactively.

---

## 5. content-draft-from-brief (event-triggered)

Same two patterns as lead-enrichment-brief. The trigger is a project-tracker status change.

### Pattern A: Notion webhook → hermes chat

```bash
hermes chat \
  --skill content-draft-from-brief \
  --query "A brief just moved to ready-for-drafting in the project tracker. \
           Brief ID: {brief_id}. Read the brief, pull the brand voice from memory, \
           generate three distinct draft directions, and post them as a threaded reply \
           on the writer's task in Slack."
```

### Pattern B: Slack slash command

`/draft-brief <brief-id>` triggers the skill manually.

---

## 6. output-qa-check (event-triggered)

Trigger: project-tracker task moves to "ready for review" status.

### Pattern A: Notion webhook → hermes chat

```bash
hermes chat \
  --skill output-qa-check \
  --query "Task {task_id} just moved to 'ready for review' status. \
           Pull the output, run the appropriate QA checks for the output type, \
           and post the QA report as a threaded reply on the task."
```

### Pattern B: Slack slash command

`/qa <task-id>` triggers the skill manually.

---

## Managing scheduled jobs

```bash
hermes cron list                          # show all jobs
hermes cron edit <job-id>                 # update schedule, prompt, or skills
hermes cron pause <job-id>                # suspend without deleting
hermes cron resume <job-id>               # resume a paused job
hermes cron run <job-id>                  # trigger on next scheduler tick
hermes cron remove <job-id>               # delete
```

## Notes on natural-language cron prompts

Hermes cron jobs are created from a prompt, not a YAML config. The text in the prompt is the agent's instruction at fire time, so be specific:

- ✅ "Every Monday at 7am, run the weekly-business-digest skill..."
- ✅ "Every weekday at 9am, pull mentions for the last 24 hours..."
- ❌ "Do the status thing on Mondays": too vague, the agent will improvise

The `--skill` flag preloads the skill's instructions into the agent's context for that run. You can attach multiple skills to one job by repeating `--skill`.
