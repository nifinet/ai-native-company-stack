# When to Use Claude Code, When to Use Hermes

Both tools can author skills. Both can run them. They are not interchangeable. Picking the wrong one for the job is the most common reason this stack does not pay off.

---

## The short version

| You want to... | Use |
|---|---|
| Write or refine a `SKILL.md` interactively | Claude Code |
| Scaffold a new MCP server from a natural-language description | Claude Code |
| Debug a skill that's producing bad output | Claude Code |
| Run a skill on a recurring schedule, on your own infra | Hermes |
| Have the agent always-on and reachable from Slack / Telegram / Discord | Hermes |
| Maintain persistent per-unit memory that compounds across months | Hermes |
| Run a skill from Anthropic-managed cloud infra with subscription billing | Claude Code Routines |
| Run a skill that touches sensitive company data and must not leave your own infra | Hermes |

---

## Why both, not one

A reasonable question: Claude Code has Routines (Anthropic-managed cron), Desktop scheduled tasks, and `/loop` for in-session repetition. Why bother with Hermes at all?

Three reasons.

**Data sovereignty.** When a skill processes company outputs, internal Slack messages, or CRM exports, that data is the company's most sensitive asset. Hermes runs on your own infrastructure (a VPS, a NAS, a Mac mini in the corner of the office), under your security policies, with no third party in the data path. For internal-team automation, Routines are fine. For anything touching customer-facing work or revenue data, the data-flow story matters.

**Cost shape.** Claude Code is subscription-based. Hermes is MIT-licensed and free to run; you only pay for LLM tokens. For a company with five or ten skills running on cron multiple times a week, the math typically favors a self-hosted runtime once you exceed the included subscription quota.

**Open extensibility.** Hermes's seven terminal backends (local, Docker, SSH, Singularity, Modal, Daytona, Vercel Sandbox) let you run skills in whichever environment fits the workload. A heavy data-processing skill can run on Modal. A skill that needs your local file system can run on the office Mac mini. This is operator infrastructure, not vendor infrastructure.

The shared format (agentskills.io) means a skill you write for Hermes runs in Claude Code without changes, and vice versa. The unit of work is portable. The runtime decision is separate from the authoring decision.

---

## The authoring loop

Claude Code is the better authoring environment because:

1. It has your codebase in context. When you ask Claude Code to scaffold an MCP server for Pipedrive, it reads your existing patterns, your style, your other servers, and matches them.
2. It iterates fast. You describe a problem, Claude Code proposes a fix, you accept or push back. This is a developer's loop, not an operator's loop.
3. It can test the skill end-to-end interactively before deployment.

Hermes is the better runtime because:

1. It runs without your supervision.
2. It maintains memory across runs.
3. It reaches into platforms your team already uses.

The pattern is: author in Claude Code, deploy to Hermes. The skill folder lives in your repo and is symlinked into Hermes's skills directory. When you edit the skill in Claude Code, Hermes picks up the change on the next run.

---

## When Claude Code Routines beat Hermes

Routines are the right call when:

- The task is internal and doesn't touch customer-facing or revenue data
- You don't want to run any infrastructure
- The task ties to GitHub events (Routines support GitHub triggers natively)
- Your team is already paying for the Claude subscription and the marginal cost is zero

Examples that fit Routines well:
- Morning PR review of your own internal repos
- Weekly dependency audit on internal tools
- Nightly CI failure analysis

For these, set up a Routine via the Claude Code web UI or `/schedule` in the CLI. No need to bring Hermes into it.

---

## When Hermes beats Routines

Hermes is the right call when:

- The task touches company data
- The task requires persistent per-unit memory that compounds
- You want the agent reachable from Slack DMs, Telegram, Discord, or WhatsApp (Routines do not currently expose this surface natively)
- You want full control of the LLM provider (Hermes supports Nous Portal, OpenRouter, OpenAI, local vLLM, or any compatible endpoint)
- You want the agent's environment to be portable across machines (run the same agent on your laptop, your VPS, and a Modal serverless backend with the same config)

The six skills in this repo all fall into this category. They process company data and depend on per-unit memory that compounds. They are Hermes jobs.

---

## A common split

Most companies that run both tools end up with a split that looks like this:

- **Routines (Claude Code, Anthropic-hosted)**: internal team automation (PR review, dependency audits, internal docs sync)
- **Hermes Agent (self-hosted)**: anything that touches customer-facing work or revenue data (business digests, output QA, lead enrichment, the morning radar)

Author both kinds in Claude Code. Deploy each to the right runtime.

---

## What this stack does not solve

Neither tool turns the company's strategy upside down. They both run on top of a clear operating model. If the company does not know what its customers value, what its voice rules are, or who its owners are, the skills will produce confident-sounding but generic output, and the team will rightly distrust them.

The operator's job before deploying any of this is to make sure the inputs the skills need are real: a populated units list with voice rules and banned topics, a per-unit memory namespace seeded with the basics, a project tracker the team actually updates, and a CRM the team actually maintains. The agent's output is downstream of those inputs. Garbage in, glossy garbage out.

When the inputs are clean, the stack pays off. When they are not, no amount of agent-tuning fixes the gap.
