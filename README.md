<div align="center">

# 🏢 AI-Native Company Stack

**Author the agents in Claude Code. Run them on your own infra with Hermes Agent.**

A complete, working stack for automating the six recurring jobs every company still does by hand.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)
[![agentskills.io](https://img.shields.io/badge/agentskills.io-compliant-orange?style=flat-square)](https://agentskills.io)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue?style=flat-square)](https://modelcontextprotocol.io)
[![Built with Claude Code](https://img.shields.io/badge/built%20with-Claude%20Code-7C3AED?style=flat-square)](https://claude.ai/code)
[![Runtime: Hermes Agent](https://img.shields.io/badge/runtime-Hermes%20Agent-10B981?style=flat-square)](https://hermes-agent.nousresearch.com)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](#contributing)

[Quick start](#-quick-start) · [Architecture](#%EF%B8%8F-architecture) · [The six skills](#-the-six-skills) · [MCP servers](#-mcp-servers) · [FAQ](#-faq) · [Article](article.md)

</div>

---

## 🧭 Table of contents

- [What this is](#-what-this-is)
- [Quick start](#-quick-start)
- [Architecture](#%EF%B8%8F-architecture)
- [What's included](#-whats-included)
- [The six skills](#-the-six-skills)
- [How the two tools split the job](#-how-the-two-tools-split-the-job)
- [MCP servers](#-mcp-servers)
- [Memory layer](#-memory-layer)
- [Configuration reference](#%EF%B8%8F-configuration-reference)
- [Example output](#-example-output)
- [Roadmap](#-roadmap)
- [FAQ](#-faq)
- [Contributing](#-contributing)
- [Acknowledgments](#-acknowledgments)
- [License](#-license)

---

## 🎯 What this is

Most companies run on six recurring jobs that still get done by hand:

| Job | What it costs in human time |
|---|---|
| Weekly status notes per team, account, and product line | 4-6 hours per owner per week |
| Briefs on new leads | 30-60 min per inbound lead |
| First drafts of content | 2-4 hours per piece |
| Daily mention + competitor checks | 30 min per morning per operator |
| Internal handoffs and retros | 2-3 hours per week per team |
| Final QA before anything leaves the building | 30-90 min per output |

This repo automates all six on a stack of two free, open tools.

![The six jobs: three on a clock, three on an event](assets/illustrations/the-six-jobs.png)

**Stack at a glance:**

- 🤖 **Six working skills**. Drop them into Hermes and they run.
- 🔌 **Generic CRM template**. Adapt to HubSpot, Salesforce, Pipedrive, Close, Folk, Attio, or any CRM.
- 🧱 **Two complete MCP servers**. Pipedrive (CRM) and Notion (project tracker).
- 📜 **Setup guide**. End-to-end walkthrough from zero to one running skill.
- 🔐 **Self-hosted, MIT-licensed**. Your data stays on your own infrastructure.

---

## ⚡ Quick start

```bash
# 1. Install both tools (one curl each)
curl -fsSL https://claude.ai/install.sh | bash
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash

# 2. Clone this repo
git clone https://github.com/thoughtpilot99/ai-native-company-stack.git
cd ai-native-company-stack

# 3. Install the six skills into Hermes
./install.sh

# 4. Open Claude Code in the repo
claude
```

> 📖 **For the full walkthrough**, see [docs/setup.md](docs/setup.md).

After bootstrap, you'll have all six skills available in Hermes:

```bash
$ hermes skills list

NAME                        CADENCE         DELIVERY
─────────────────────────────────────────────────────────────────
weekly-business-digest      Mon 07:00       unit's Slack channel
lead-enrichment-brief       on CRM event    DM to deal owner
content-draft-from-brief    on brief ready  thread on writer's task
morning-radar               daily 09:00     #radar
weekly-retro-prep           Fri 16:00       #leadership
output-qa-check             on task review  thread on task
```

---

## 🏗️ Architecture

### Build-to-deploy flow

```mermaid
flowchart LR
    Dev[You + Claude Code] -->|writes SKILL.md| Folder[Shared skill folder]
    Folder -->|symlinked into| Hermes[Hermes runtime]
    Hermes -->|cron / event triggers| Skill[Skill executes]
    Skill <-->|MCP tools| CRM[(Your CRM)]
    Skill <-->|MCP tools| PT[(Project tracker)]
    Skill <-->|reads/writes| Mem[(Per-unit memory)]
    Skill -->|posts result| Slack[Slack / Telegram / Discord]
    Slack -->|edits + feedback| Mem

    classDef build fill:#7C3AED,color:#fff,stroke:none
    classDef runtime fill:#10B981,color:#fff,stroke:none
    classDef store fill:#3B82F6,color:#fff,stroke:none
    classDef output fill:#F59E0B,color:#fff,stroke:none
    class Dev,Folder build
    class Hermes,Skill runtime
    class CRM,PT,Mem store
    class Slack output
```

### How a skill runs end-to-end

```mermaid
sequenceDiagram
    autonumber
    participant Cron as Hermes cron
    participant Skill as weekly-business-digest
    participant Mem as Memory (FTS5)
    participant CRM as CRM MCP
    participant PT as Project tracker MCP
    participant Slack

    Cron->>Skill: Monday 07:00 fires
    Skill->>Mem: load unit.growth_team namespace
    Mem-->>Skill: voice rules, banned topics, owner
    Skill->>PT: list_tasks_for_project(growth_team, since=7d)
    Skill->>CRM: list_deals(status=all, since=7d)
    Skill->>Slack: channel_history(#growth-team, since=7d)
    PT-->>Skill: 14 task updates
    CRM-->>Skill: 6 deal updates
    Slack-->>Skill: 23 messages
    Skill->>Skill: synthesize 200-word note
    Skill->>Slack: post to the unit's channel
    Slack-->>Mem: the owner's edits feed back in
```

### Tool contract pattern

The skills never reference vendor names. They call MCP tools by standard names. The mapping happens inside each MCP server.

![The MCP contract: skills speak four standard names, vendors stay swappable](assets/illustrations/step1-mcp-contract.png)

```mermaid
flowchart TB
    subgraph Skills["Skills (vendor-agnostic)"]
        S1[weekly-business-digest]
        S2[lead-enrichment-brief]
        S3[weekly-retro-prep]
    end

    subgraph Contract["Standard tool contract"]
        T1[list_deals]
        T2[get_deal]
        T3[list_contacts]
        T4[get_contact]
    end

    subgraph Servers["One MCP server per CRM"]
        M1[pipedrive-mcp]
        M2[hubspot-mcp]
        M3[salesforce-mcp]
        M4[your-crm-mcp]
    end

    Skills --> Contract
    Contract --> Servers
    M1 -.-> P1[(Pipedrive API)]
    M2 -.-> P2[(HubSpot API)]
    M3 -.-> P3[(Salesforce API)]
    M4 -.-> P4[(Your CRM API)]

    classDef skill fill:#7C3AED,color:#fff,stroke:none
    classDef contract fill:#F59E0B,color:#fff,stroke:none
    classDef server fill:#10B981,color:#fff,stroke:none
    classDef api fill:#3B82F6,color:#fff,stroke:none
    class S1,S2,S3 skill
    class T1,T2,T3,T4 contract
    class M1,M2,M3,M4 server
    class P1,P2,P3,P4 api
```

Swap CRMs by writing one new MCP server. Skills do not change.

---

## 📂 What's included

```
ai-native-company-stack/
├── 📜 README.md                     ◄── you are here
├── 📖 article.md                    The long-form piece this repo accompanies
├── ⚙️ install.sh                    Bootstrap script
├── 📄 LICENSE                       MIT
│
├── 🤖 skills/                       Six agentskills.io-compliant skills
│   ├── weekly-business-digest/
│   │   ├── SKILL.md                 Skill instructions + frontmatter
│   │   └── scripts/                 Optional helper scripts
│   │       └── pull_context.py
│   ├── lead-enrichment-brief/
│   │   ├── SKILL.md
│   │   └── scripts/enrich.py
│   ├── content-draft-from-brief/
│   │   └── SKILL.md
│   ├── morning-radar/
│   │   └── SKILL.md
│   ├── weekly-retro-prep/
│   │   └── SKILL.md
│   └── output-qa-check/
│       └── SKILL.md
│
├── 🔌 mcp-servers/                  MCP server templates + worked examples
│   ├── README.md                    Pattern overview + tool contracts
│   ├── _crm-template/               Generic CRM skeleton (adapt to any vendor)
│   │   ├── server.py                FastMCP scaffold with CHANGEME markers
│   │   ├── requirements.txt
│   │   └── README.md                Step-by-step adaptation guide
│   ├── pipedrive-mcp/               Complete Pipedrive example
│   │   ├── server.py
│   │   ├── requirements.txt
│   │   └── README.md
│   └── notion-projects-mcp/         Complete Notion projects example
│       ├── server.py
│       ├── requirements.txt
│       └── README.md
│
├── 📋 examples/
│   ├── units.yml.example            Units list schema with comments
│   └── cron-commands.md             Exact hermes cron create commands
│
└── 📚 docs/
    ├── setup.md                     End-to-end install walkthrough
    ├── claude-code-vs-hermes.md     When to use which tool
    └── verified-sources.md          Citation trail for every technical claim
```

---

## 🤖 The six skills

Each skill is one folder with one `SKILL.md` file following the [agentskills.io spec](https://agentskills.io/specification). The frontmatter requires only `name` and `description`; everything else is optional.

A unit is whatever slice of the company you want one note about: a team, an account, or a product line.

| # | Skill | Trigger | Delivery | What it does |
|---|---|---|---|---|
| 1 | [`weekly-business-digest`](skills/weekly-business-digest/SKILL.md) | Cron · Mon 7am | The unit's Slack channel | One status note per active unit from project tracker + CRM + the unit's Slack channel |
| 2 | [`lead-enrichment-brief`](skills/lead-enrichment-brief/SKILL.md) | Event · new CRM lead | DM to the deal owner | One-page brief with TL;DR, prior touches, why-now, risk flags |
| 3 | [`content-draft-from-brief`](skills/content-draft-from-brief/SKILL.md) | Event · brief ready | Thread on the task | Three rough drafts in your brand voice, differing in hook, thesis, and structure |
| 4 | [`morning-radar`](skills/morning-radar/SKILL.md) | Cron · daily 9am | `#radar` | Ranked digest of mentions, competitor moves, buying signals |
| 5 | [`weekly-retro-prep`](skills/weekly-retro-prep/SKILL.md) | Cron · Fri 4pm | `#leadership` | Retro doc with wins, misses, snapshots, questions for Monday |
| 6 | [`output-qa-check`](skills/output-qa-check/SKILL.md) | Event · task to review | Thread on the task | Link integrity, banned words, brand voice, naming, version |

> 💡 **Sequencing tip:** Start with skill 1 (business digests). High payoff per hour, low risk, obvious failure modes from the first run. The memory-heavy skills (lead enrichment, content drafting) get better over weeks as the owner's edits feed back into memory.

---

## 🧰 How the two tools split the job

| Job | Use Claude Code | Use Hermes Agent |
|---|---|---|
| Write a new skill | ✅ | |
| Iterate on a skill's prompt | ✅ | |
| Scaffold an MCP server | ✅ | |
| Debug an existing skill | ✅ | |
| Run a skill on cron | | ✅ |
| Run from Slack / Telegram / Discord | | ✅ |
| Maintain per-unit memory across runs | | ✅ |
| Process company data on your own infra | | ✅ |
| Internal team automation (PR reviews, dep audits) | ✅ (Routines) | |

Claude Code is the build environment. Hermes is the runtime. They share the same skill format, so skills move between them without rewriting.

> 📄 **For the long form**, see [docs/claude-code-vs-hermes.md](docs/claude-code-vs-hermes.md).

---

## 🔌 MCP servers

The skills call a small set of standard tool names. Each MCP server translates those names into its vendor's actual API calls.

### CRM contract

Every skill that touches the CRM calls these four tools:

| Tool | Purpose |
|---|---|
| `list_deals(status, limit)` | List deals filtered by status |
| `get_deal(deal_id)` | Fetch one deal with custom fields |
| `list_contacts(query, limit)` | List or search contacts |
| `get_contact(contact_id)` | Fetch one contact |

### Project tracker contract

Every skill that reads project state calls these four:

| Tool | Purpose |
|---|---|
| `list_projects(filter_status)` | List projects, optionally filtered |
| `get_project(project_id)` | Fetch one project page |
| `list_tasks_for_project(project_id, status)` | List tasks under a project |
| `recent_updates(project_id, since_iso)` | Tasks edited since a timestamp |

### Supported vendors

| Vendor | CRM | Project Tracker | Auth pattern | Status |
|---|:---:|:---:|---|---|
| Pipedrive | ✅ (worked example) | | API key in `api_token` query param | Shipped |
| Notion | | ✅ (worked example) | Bearer (integration token) | Shipped |
| HubSpot | 🔧 (adapt template) | | Bearer (Private App token) | Template ready |
| Salesforce | 🔧 (adapt template) | | OAuth bearer | Template ready |
| Close | 🔧 (adapt template) | | Bearer | Template ready |
| Folk | 🔧 (adapt template) | | Bearer | Template ready |
| Attio | 🔧 (adapt template) | | Bearer | Template ready |
| ActiveCampaign | 🔧 (adapt template) | | API key in `Api-Token` header | Template ready |
| Copper | 🔧 (adapt template) | | API key + email in headers | Template ready |
| Zoho CRM | 🔧 (adapt template) | | OAuth bearer | Template ready |
| Linear | | 🔧 (adapt pattern) | API key in header | Pattern in repo |
| Airtable | | 🔧 (adapt pattern) | Bearer | Pattern in repo |
| Asana | | 🔧 (adapt pattern) | Bearer | Pattern in repo |
| ClickUp | | 🔧 (adapt pattern) | API key in header | Pattern in repo |

> 🔧 **Legend:** ✅ ready to use as-is · 🔧 use `_crm-template/` and follow the [adaptation guide](mcp-servers/_crm-template/README.md)

### Adding a new CRM

```bash
cp -r mcp-servers/_crm-template mcp-servers/my-crm-mcp
cd mcp-servers/my-crm-mcp
# Edit server.py:
#   1. Rename env var (CRM_API_KEY → HUBSPOT_API_KEY, etc.)
#   2. Set API_BASE
#   3. Swap auth pattern in _call()
#   4. Fill four endpoint placeholders
# Test:
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python server.py
# Register with Hermes:
hermes config set  # or hermes dashboard
```

No skill edits required.

---

## 🧠 Memory layer

Hermes keeps cross-session memory using FTS5 full-text search plus an LLM summarization pass. Each unit gets its own namespace.

![The memory loop: one namespace per unit, the owner's edits feed back, the draft compounds](assets/illustrations/step4-memory-loop.png)

```yaml
unit.growth_team:
  owner: "VP Growth"
  active_work:
    - "Q3 outbound to mid-market SaaS"
    - "activation email series"
  voice_rules:
    max_sentence_length: 18
    banned_phrases: ["synergy", "best in class", "next-gen"]
    em_dashes: forbidden
  banned_topics:
    - "the unannounced pricing change"
    - "the partnership under NDA"
  what_the_owner_rewrites:
    - "Always shortens the deal-movement section. Drops the word 'pipeline'."
    - "Cuts forward-looking commitments unless they're in the tracker."
  recent_winners:
    - <link to last week's note the owner barely edited>
```

> 🔁 **Why this works:** Week one's draft reads like a sharp new hire's first try. Week ten reads closer to what the owner would have written, because the agent has watched them edit nine drafts and learned what they keep and what they cut.

---

## ⚙️ Configuration reference

### Environment variables

| Variable | Required by | Purpose |
|---|---|---|
| `HERMES_HOME` | `install.sh` | Override Hermes config dir (default `~/.hermes`) |
| `PIPEDRIVE_API_KEY` | `pipedrive-mcp` | Pipedrive API token |
| `NOTION_TOKEN` | `notion-projects-mcp` | Notion integration token |
| `NOTION_PROJECTS_DB_ID` | `notion-projects-mcp` | Notion projects database ID |
| `NOTION_TASKS_DB_ID` | `notion-projects-mcp` | Notion tasks database ID |
| `CRM_API_KEY` | `_crm-template` | Generic CRM API key (rename when adapting) |
| `CRM_API_BASE` | `_crm-template` | Generic CRM API base URL (rename when adapting) |

### Hermes CLI cheat sheet

```bash
# Skills
hermes skills list                       # show installed skills
hermes skills install <url-or-id>        # install from registry or URL
hermes skills update                     # pull upstream changes
hermes skills uninstall <skill>          # remove

# Cron
hermes cron create --skill <name> "<prompt>"   # schedule a skill
hermes cron list                               # show all scheduled jobs
hermes cron edit <job-id>                      # update schedule
hermes cron pause <job-id>                     # suspend without deleting
hermes cron resume <job-id>                    # resume
hermes cron run <job-id>                       # trigger on next tick
hermes cron remove <job-id>                    # delete

# One-shot execution
hermes chat -s <skill> -q "<prompt>"           # run a skill once

# Memory
hermes memory setup                            # interactive provider selection
hermes memory status                           # show current config
hermes memory off                              # disable external provider

# Platforms
hermes gateway setup                           # connect Slack/Telegram/Discord
hermes slack manifest --write                  # generate Slack app manifest
hermes whatsapp                                # WhatsApp pairing
hermes auth                                    # manage OAuth credentials

# Diagnostics
hermes doctor                                  # diagnose issues
hermes dashboard                               # web UI
```

---

## 💬 Example output

A business digest as it lands in Slack:

```
## Growth Team

🚩 Two deliverables slipped past target this week.

The team closed the homepage rebuild and the activation email series on
schedule. The Q3 outbound campaign launched on time, but paused after
two days when the head of growth flagged inbox-warming concerns.
Pipedrive shows the renewal call set for May 22. Three new tickets
opened this week, two asking for custom dashboards we haven't scoped or
quoted. The slipped deliverables are the analytics audit (target May 8,
now in review) and the H2 content calendar (target May 12, still in
draft, stuck on a stakeholder review that didn't happen Wednesday). The
owner is meeting the head of growth on Friday to walk through both. The
outbound work has a remediation plan ready for the campaign restart on
Monday.
```

The owner reads it, edits it in the channel, and acts on it. The agent watches what they kept and what they cut. Next Monday's draft moves a little closer.

---

## 🗺️ Roadmap

### v0.1 (shipped)

- ✅ Six core company-ops skills following agentskills.io spec
- ✅ Generic CRM MCP template + Pipedrive worked example
- ✅ Notion projects MCP (worked example)
- ✅ Setup guide + cron command reference
- ✅ Vendor-agnostic tool contracts (skills swap CRMs without edits)

### v0.2 (planned)

- 🔄 `_project-tracker-template/` for generic project-tracker adaptation
- 🔄 HubSpot + Salesforce worked examples
- 🔄 Linear MCP example
- 🔄 Webhook receiver helper (Cloudflare Worker / Vercel function template) for event-triggered skills
- 🔄 `unit-onboarding` skill (auto-build a unit namespace from a public website)

### v0.3 (planned)

- ⏳ `invoice-followup` skill (payments + reminders)
- ⏳ `proposal-draft` skill (from discovery notes + similar past deals)
- ⏳ Stripe MCP for invoicing data
- ⏳ Gmail / Outlook MCP for email thread context
- ⏳ A skill self-review eval suite

### Wishlist

- 🌟 Multi-CRM support per company (different CRMs for different units)
- 🌟 Notion-native units list (replace `units.yml`)
- 🌟 A "what changed this quarter" skill that diffs successive memory snapshots
- 🌟 Web dashboard that wraps the cron jobs and memory namespaces

> 💡 Want one of the wishlist items sooner? Open an issue or submit a PR.

---

## ❓ FAQ

<details>
<summary><b>Do I need both Claude Code AND Hermes Agent?</b></summary>

Yes for the full pattern. Claude Code is the build environment (writing and iterating on skills, scaffolding MCP servers). Hermes is the runtime (running skills on cron, maintaining memory, reaching into Slack). You can technically run skills inside Claude Code Routines if you want a single-tool setup, but you give up self-hosting, persistent memory across sessions, and the messaging gateway. For company-ops work, both tools earn their keep.

</details>

<details>
<summary><b>What does "vendor-agnostic" actually mean here?</b></summary>

Every skill in this repo calls MCP tools by their standard names (`list_deals`, `list_projects`, etc.). They never reference a vendor name like `pipedrive.list_deals`. The mapping from "standard name" to "vendor's actual API call" happens inside each MCP server. If you swap CRMs, you write one new MCP server. Every skill keeps working without any edits to the skill files themselves.

</details>

<details>
<summary><b>How much does this cost to run?</b></summary>

Both tools install for free. Costs:
- **Hermes Agent**: $0/month for the runtime itself (MIT licensed, you host it)
- **LLM tokens**: you pick the provider. Estimate $20-100/month for a company running ten units depending on model choice and skill frequency.
- **Claude Code**: your existing Claude subscription
- **Infrastructure**: $5-20/month if you run Hermes on a small VPS, or $0 on a Mac mini you already own

</details>

<details>
<summary><b>What if a skill outputs something bad?</b></summary>

Every customer-facing skill in this repo has a human-in-the-loop step. The agent drafts; the human edits and ships. Business digests land in a Slack channel the owner reviews before acting. Lead briefs land in deal records that sales owners read before the call. Content drafts go to writers, not straight out the door. The pattern is "agent drafts, human ships," not "agent ships."

</details>

<details>
<summary><b>Can I run this without exposing my CRM data to a third-party LLM?</b></summary>

Yes. Hermes supports local LLM endpoints (vLLM, llama.cpp, Ollama, any OpenAI-compatible endpoint). Configure the LLM provider during `hermes setup` and point it at your local model. Your CRM data, project tracker data, and unit memory never leave your infrastructure.

</details>

<details>
<summary><b>How long does the memory take to start paying off?</b></summary>

Depends on how often the skill runs and how much the owner edits the drafts. Weekly skills (business digests, retro prep) typically need 6-10 cycles before the agent's draft requires minor edits instead of major rewrites. Daily skills (morning radar) get there faster. Event-triggered skills (lead enrichment) improve based on volume. High-traffic companies see meaningful improvement faster.

</details>

<details>
<summary><b>What if Hermes ships a breaking change to its CLI?</b></summary>

The skill format (agentskills.io) is the stable surface. CLI commands (`hermes cron create`, `hermes skills install`, etc.) may evolve. Watch the [Hermes Agent releases](https://github.com/NousResearch/hermes-agent/releases) for breaking changes, and consult `hermes <command> --help` for the current syntax. The skills in this repo do not depend on CLI specifics. They only depend on the open skill format.

</details>

<details>
<summary><b>Can multiple people on the team trigger skills?</b></summary>

Yes. Once `hermes slack manifest --write` is configured and the Slack app is installed, every skill exposes as a Slack slash command. Any team member in the workspace can run `/skill-name`. For cron-triggered skills, no one needs to do anything; they fire on schedule.

</details>

<details>
<summary><b>Is this production-ready?</b></summary>

It's working code. It is not "enterprise" software (no SLAs, no dedicated support, no compliance certifications). Two reasonable patterns: (1) run it on a single VPS for your own company, ship it, iterate, or (2) fork it, harden it for your environment, and maintain your own copy. The MIT license allows both.

</details>

<details>
<summary><b>How do I contribute a new MCP server?</b></summary>

See [Contributing](#-contributing) below. The short version: copy `_crm-template/`, adapt it, test it locally, and open a PR with the new server folder + README. Same for project trackers, billing systems, or any other vendor.

</details>

---

## 🤝 Contributing

PRs welcome for:

- 🔌 **New MCP servers** for CRMs, project trackers, billing, support, or anything else with an HTTP API
- 🤖 **New skills** for company-ops workflows we haven't covered (proposal generation, invoice followups, churn alerts)
- 🐛 **Bug fixes** in existing skills or servers
- 📖 **Documentation improvements**, especially in `docs/` and the per-skill SKILL.md files
- 🌐 **Translations** of the docs

### Process

1. Open an issue describing what you want to add (skip for typo fixes)
2. Fork the repo
3. Make the change in a feature branch
4. Test locally (run the skill in Claude Code, deploy to Hermes if applicable)
5. Open a PR with:
   - A short description of what changed
   - Why it matters
   - How you tested it

### Style

- **Prose**: plain language. No em dashes. No "it's not X, it's Y" constructions. No architectural buzzphrases. Match the voice of [article.md](article.md).
- **Code**: type hints on every public function. Docstrings that explain when and why to use the function. Format with `black` for Python.
- **SKILL.md files**: follow the agentskills.io spec exactly. `name` and `description` are required; everything else is optional. Keep the body under 500 lines.

---

## 🙏 Acknowledgments

This stack exists because of these projects:

- **[Anthropic Claude Code](https://claude.ai/code)**. The build environment.
- **[Nous Research Hermes Agent](https://hermes-agent.nousresearch.com)**. The autonomous runtime.
- **[agentskills.io](https://agentskills.io)**. The open skill spec that lets skills move freely between agents.
- **[Model Context Protocol](https://modelcontextprotocol.io)**. The standard for connecting agents to tools.
- **[FastMCP](https://github.com/jlowin/fastmcp)**. The Python helper that makes MCP servers small.

Plus the open-source CRM and project-tracker APIs we map to: Pipedrive, HubSpot, Salesforce, Close, Folk, Attio, ActiveCampaign, Copper, Zoho, Notion, Linear, Airtable, Asana, ClickUp.

---

## 📜 License

[MIT](LICENSE) © 2026 AI-Native Company Stack contributors

> 📖 **Want the long-form rationale?** Read [the article](article.md) that this repo accompanies.

<div align="center">

---

**Made for operators running their company on agents.**

[Quick start](#-quick-start) · [Architecture](#%EF%B8%8F-architecture) · [The six skills](#-the-six-skills) · [Article](article.md) · [Setup](docs/setup.md)

</div>
