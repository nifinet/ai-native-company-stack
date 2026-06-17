# How to Run Your Company on a Claude Code + Hermes Agent Stack

![Cover: Run your company on a Claude Code + Hermes stack](assets/illustrations/cover.png)

This year we were going to hire five more developers at Sortlist. We hired none.

None.

The budget went to agents and the tokens they run on instead. I run 14 of them now. They scrape, write, analyze, and engage around the clock for about $400 a month in API calls, and between them they do the work those five hires were going to do. That is the shift almost nobody has priced in yet. In a few years every company will carry two budgets, one for salaries and one for tokens, and anyone who misses what is happening right now will be at the back of the pack within months.

![Salary budget vs token budget: five hires reallocated to fourteen agents at $400 a month](assets/illustrations/thesis-two-budgets.png)

I want to show you the actual stack, because the thesis is easy to nod along to and the build is where people stall.

## What the fleet does all day

Start with the one I point to first. Her name is Sara. She reviews our pull requests, fixes bugs straight off Notion tickets, ships small features, digs through Sentry errors, and answers questions about our codebase in Slack. We built her this quarter in the place of that next engineering hire. What she changed was bigger than one hire. She changed who gets to build at all. When we went all in on AI in January, ten people could touch our codebase. By March, seventy could, because anyone in the company could open Slack and type "hey Sara, can you fix this?" Forty-eight pull requests in eighteen days, thirty-one merged. A PM shipped translations across four languages from one message. A designer pushed a UI change for $6.76.

The rest of the fleet works while I sleep. Before I go to bed I hand them the night shift: watch for funding rounds in our market, track who our targets are hiring, flag what competitors shipped. By the time I open my laptop the night's progress is sitting in Slack, sorted, with the three things I should look at first on top. One of them records my meetings and tells me, every week, where I drifted from the objectives I set at the start of the year. It is the closest thing I have to a chief of staff and it costs what the tokens cost.

None of this runs on a platform I bought. It runs on two tools and some wiring, and the wiring is the part worth writing down.

## The mental model before the build

Your timeline is busy telling you Claude just put every agency and every SDR out of business. From the inside it is calmer than that. Nobody serious is firing their team. They are moving the repeating work onto the token budget and keeping their people for the decisions a person still has to own.

The reason a stack like this works is a single idea about interfaces. People get a UX, other software gets an API, and an agent gets a command line, the same one your engineers already live in, on its own machine, on a schedule. Once you see your company as something an agent operates through that command line rather than a dashboard a human clicks, the build gets obvious, and so does the split between the two tools you need.

Claude Code is Anthropic's CLI. You install it, open it in a folder, tell it what you want, and it writes the automation against your Claude subscription. That is the build environment. Hermes Agent is Nous Research's open-source runtime: one curl command, MIT licensed, free to run, and it is where the agents live once they work, running on a schedule on a server you control and posting into Slack. You pay for the model tokens and pick the provider yourself, from Nous Portal to a local model. Both read the same skill format, the open spec at [agentskills.io](https://agentskills.io), so a skill written in Claude Code runs in Hermes untouched.

## The six jobs worth handing over first

Before the build, the map. These six are the jobs almost every company still does by hand, the ones that pay back the week you automate them. Three run on a clock. Three fire on an event. The rest of this guide builds the first two end to end and gives you the shape of the other four.

![The six jobs: three on a clock, three on an event](assets/illustrations/the-six-jobs.png)

I packaged all six into a repo: six working skills, two complete MCP servers, the vendor templates, and the exact commands to schedule each one. It is the finished version of everything below. **Comment STACK and I will send it over.** Now the build, step by step.

## Step 1. Write the connection layer before you write a single agent

The instinct is to start with the agent. Start with the wiring instead, because the wiring is what keeps you from rebuilding everything the day you change a tool.

A skill never names Pipedrive or HubSpot. It calls four standard tools, `list_deals`, `get_deal`, `list_contacts`, `get_contact`, and a small MCP server sits underneath and maps those names onto whatever CRM you run. Open Claude Code in an empty folder and give it this:

```
Set up an agent project. Create units.yml with one example unit: a team,
its owner, and its Slack channel. Then write two MCP servers using FastMCP,
type hints on every tool, each reading its API key from an env var:
  - a CRM server exposing list_deals, get_deal, list_contacts, get_contact
  - a project-tracker server exposing list_projects, get_project,
    list_tasks_for_project, recent_updates
Then give me a generic _crm-template I can clone for any other vendor.
```

**What good looks like.** Claude Code writes two small Python files and a template folder. You set two env vars, run each server once, and get real rows back from your own CRM and tracker.

**Where it breaks.** The trap is letting a skill call `pipedrive_list_deals` directly because it is faster in the moment. Do that and every skill is welded to one vendor, and the day you switch you rewrite all six. Keep the four standard names in front of the vendor and switching CRMs costs you one new server and zero skill edits.

![The MCP contract: skills speak four standard names, vendors stay swappable](assets/illustrations/step1-mcp-contract.png)

## Step 2. Build and schedule your first agent

A skill is one folder with one `SKILL.md`. A few lines of frontmatter the runtime reads at startup, then the instructions, then the failure modes. The agentskills.io spec only requires `name` and `description`. Everything under that is you telling the agent how to behave when the world is messy. Build the Monday digest first, because it pays back on the first run and its failure modes are obvious:

```
Write a skill at weekly-business-digest/SKILL.md following the agentskills.io
spec. Frontmatter: name, description, a weekly cadence, a compatibility note
that it needs the CRM and project-tracker MCPs. Body:
  - For each active unit in units.yml, pull the last 7 days from the CRM
    server, the tracker server, and the unit's Slack channel.
  - Write a 200-word note per unit in plain prose, no bullet lists, and post
    it to the unit's channel.
  - Open the note with a one-line flag if there is a missed deadline, a
    stalled deal, or an incident.
Failure modes: if a source is unreachable, write from what is left and flag
the gap. If a unit had zero activity, say so instead of inventing it.
```

Test it in the same Claude Code session against real data, tighten the prompt until the draft stops needing a rewrite, then hand it to the runtime and name the cadence in plain language:

```bash
curl -fsSL https://claude.ai/install.sh | bash
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash

hermes setup            # pick a model provider, enable tools
hermes gateway setup    # connect Slack
hermes slack manifest --write

ln -s "$(pwd)/weekly-business-digest" ~/.hermes/skills/
hermes cron create --skill weekly-business-digest \
  "Every Monday at 7am, run this skill for all active units in units.yml. Post each note to the unit's Slack channel."
hermes cron list
```

**What good looks like.** A note you would forward as is. Worst news first, plain sentences, no dashboard. `hermes cron list` shows the job, and at 7:01 Monday the note is in the channel before anyone is at their desk.

**Where it breaks.** Skip the failure modes and the first time your CRM times out the agent invents a plausible status and posts it. Confident fiction in a channel people trust is worse than an empty channel. Spell out what it does when a source is missing, every time.

![Anatomy of a SKILL.md: frontmatter, steps, failure modes, feeding the Monday note](assets/illustrations/step2-skill-anatomy.png)

## Step 3. Add a second agent that watches the outside world

Where the first skill reads your own systems, this one watches the open web. It is the night-shift agent from the top of this piece, the one tracking funding rounds, hires, and competitors while I sleep, written down so it runs the same way every morning. Same shape as the digest:

```
Write a skill at morning-radar/SKILL.md following the agentskills.io spec. Read
a watchlist from memory: our company and product names, our competitors, and
the buying signals that matter to us (funding, key hires, a competitor named in
public). Every morning, sweep X, LinkedIn, Reddit, Hacker News, and the open
web for the last 24 hours. De-duplicate across sources. Rank into tiers:
in-market signals first, then competitor moves, then our own mentions. Post one
digest to #radar with a one-line suggested move on each item (reply, DM,
monitor, ignore). Suppress anything already surfaced in the last 7 days unless
its engagement has tripled.
```

Schedule it the same way, `hermes cron create --skill morning-radar "Every day at 9am..."`. The three event-driven skills (a lead brief when a lead lands, a draft when a brief is marked ready, a QA pass when something hits review) do not run on a clock. Hermes does not ship a webhook receiver yet, so you run a one-file receiver, a Cloudflare Worker or a Vercel function, that catches the webhook and calls the skill directly with `hermes chat --skill lead-enrichment-brief --query "..."`. If you are not ready to host a receiver, expose the skill as a Slack slash command from the manifest and let a person fire it.

**What good looks like.** One digest a day, the three things that matter sitting on top, a suggested move beside each so reading it takes thirty seconds and ends in a decision.

**Where it breaks.** Leave out the de-duplication and the 7-day suppression and the radar reposts the same viral thread every morning. People learn to scroll past it inside a week, and a channel everyone scrolls past is the same as no channel at all.

![The morning radar: five sources, de-duped, ranked into tiers, one digest with a move on each](assets/illustrations/step3-radar.png)

## Step 4. Give every skill memory, or it stays a stranger

An agent that forgets everything between runs writes the same generic note every week, the owner rewrites all of it, and within a month they stop reading the draft. Memory is the difference between a clever demo and something a team trusts. Hermes keeps it across runs with FTS5 search and an LLM pass that condenses old runs into stable facts, in `~/.hermes` by default or an external provider you point it at. Give every unit a namespace and load it at the top of each run:

```yaml
unit.growth_team:
  owner: "VP Growth"
  active_work: ["Q3 outbound to mid-market SaaS", "activation email series"]
  voice_rules:
    max_sentence_length: 18
    banned_phrases: ["synergy", "best in class"]
  off_limits: ["the partnership under NDA"]
  the_owner_always: "shortens the deal section and cuts the word 'pipeline'"
  kept_almost_unedited: <link to last week's note>
```

**What good looks like.** Week one the digest reads like a sharp new hire's first draft. By week ten it reads like the owner wrote it, because the agent has watched nine rounds of their edits and folded them in. The same store is open in Claude Code when you tune a prompt, so you are always editing against what the runtime sees.

**Where it breaks.** Teams treat memory as a nice-to-have and ship without it. Then they judge the agent on its cold-start output, decide it is mediocre, and quietly turn it off in week three, one week before it would have started sounding like them.

![The memory loop: one namespace per unit, the owner's edits feed back, the draft compounds](assets/illustrations/step4-memory-loop.png)

## Step 5. Let the internal agents tune themselves, gate the ones a customer sees

The agents that earn their keep do not stay still. I built an autoresearch loop into our outbound, borrowed from Ole Lehmann's method. After ten campaigns it began rewriting the copywriter prompt on its own: try a version, score the replies, keep it or revert. You want that, with a fence around it.

**What good looks like.** Two tiers. Internal skills like the radar and the retro edit their own prompts freely. Anything a customer sees proposes the change and waits. When it proposes one, you open Claude Code, read the diff, and decide. The agent runs the experiment and you keep the final say.

**Where it breaks.** Let a customer-facing skill self-edit with no review and the day it decides a more "compelling" subject line means a more aggressive one, it ships to your whole list before a human sees it. That is what the tier split is for.

![Two-tier self-improvement: internal skills tune freely, customer-facing ones wait for a human](assets/illustrations/step5-self-improve.png)

## Step 6. Make failure loud

Agents break. The only failure that hurts is the silent one. A skill that throws an error and stops looks, from the outside, exactly like a skill that had nothing to report, so nobody notices it is dead until something visible breaks weeks later.

**What good looks like.** On failure a skill retries, logs to a dedicated channel, and posts a stub rather than nothing. If it cannot build the digest because a system is down, it says so in the channel: "tracker is down, here is last week's." You would rather read that than read silence and assume all is well.

**Where it breaks.** No error channel and no stub. The agent fails politely into the void, the Monday note simply does not arrive, everyone assumes a quiet week, and the deal that went sideways surfaces a month later in a place that costs ten times more to fix.

![Make failure loud: a silent agent looks like a working one; retry, log, post a stub](assets/illustrations/step6-loud-failure.png)

## What it looks like once it is running

Put the six together and the week changes shape. Monday morning the digests are already written and the owners are editing rather than assembling. New leads arrive with a one-page brief attached before the first call. Drafts wait in the writer's queue instead of a blank page. The radar has already flagged the three things worth a reply. Friday's retro builds itself. Nothing on that list needed a meeting, and none of it sits on a salary line anymore.

That is the part the headline misses. The agents take the work the team never wanted, the copying and the collating and the 7am assembly, and hand back the hours. We skipped five hires and the work they would have absorbed still gets done, while the people already here spend their week on the problems that need them.

## Start with one

You do not need the whole fleet to feel this. Build the Monday digest from Step 2 and watch one owner stop dreading Monday assembly. Then build the radar. The stack compounds because each skill you write teaches you the shape of the next, and the contract layer means none of them break when your tools change underneath them.

If you would rather start from a working base than a blank folder, I packaged all six skills and the two MCP servers into a repo, tested, with the templates and the exact cron commands. **Comment STACK and I will send it to you.**
