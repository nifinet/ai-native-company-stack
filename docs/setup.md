# Setup

End-to-end walkthrough from zero to one running skill.

---

## 1. Install Claude Code

The native installer is the recommended path on macOS, Linux, and WSL.

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Alternatives:

```bash
# macOS Homebrew
brew install --cask claude-code

# Windows PowerShell
irm https://claude.ai/install.ps1 | iex

# Windows WinGet
winget install Anthropic.ClaudeCode
```

Verify the install:

```bash
claude --version
```

First-time use: run `claude` in any project directory and you'll be prompted to log in.

---

## 2. Install Hermes Agent

```bash
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash
```

Or on Windows (early beta):

```powershell
irm https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.ps1 | iex
```

Verify and run first-time setup:

```bash
hermes --version
hermes setup
```

The `hermes setup` wizard walks through:
- Choosing an LLM provider (Nous Portal, OpenRouter, OpenAI, local vLLM, or a custom API)
- Selecting which tools to enable (web search, page extract, vision, etc.)
- Setting up the memory backend
- Connecting messaging platforms

Take the defaults if you're not sure.

---

## 3. Clone the ai-native-company-stack repo

```bash
git clone https://github.com/<your-org>/ai-native-company-stack.git
cd ai-native-company-stack
```

---

## 4. Install the six skills

```bash
./install.sh
```

This symlinks each skill folder from `skills/` into `~/.hermes/skills/` so Hermes picks them up. Each skill is a folder containing `SKILL.md` following the [agentskills.io](https://agentskills.io) spec.

Verify Hermes sees them:

```bash
hermes skills list
```

You should see all six:
- `weekly-business-digest`
- `lead-enrichment-brief`
- `content-draft-from-brief`
- `morning-radar`
- `weekly-retro-prep`
- `output-qa-check`

---

## 5. Connect Slack

```bash
hermes gateway setup
```

Pick Slack from the platform list and follow the prompts. If you want Hermes to register itself as a Slack app with slash commands, use:

```bash
hermes slack manifest --write
```

This writes a Slack app manifest you can upload at `api.slack.com/apps`. After the app is created, paste the bot token back into the Hermes setup.

Test with a dry run:

```bash
hermes chat -s weekly-business-digest -q "Dry-run the digest for one test unit and show me the output without posting."
```

---

## 6. Set up the MCP servers

The skills assume two MCP servers are registered: one CRM server and one project-tracker server. Each must implement the standard four-tool contract for its category. See [mcp-servers/README.md](../mcp-servers/README.md) for the contracts.

### CRM MCP

If your company runs Pipedrive, use the worked example directly:

```bash
cd mcp-servers/pipedrive-mcp
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export PIPEDRIVE_API_KEY=your-key-here
python server.py
```

If your company runs anything else (HubSpot, Salesforce, Close, Folk, Attio, ActiveCampaign, Copper, Zoho, or any other CRM with an HTTP API), copy the generic template and adapt it:

```bash
cp -r mcp-servers/_crm-template mcp-servers/my-crm-mcp
cd mcp-servers/my-crm-mcp
# Edit server.py: rename env var, set API_BASE, swap auth, fill endpoints
# Edit README.md and requirements.txt as needed
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export YOUR_CRM_API_KEY=...
export CRM_API_BASE=https://api.your-crm.com
python server.py
```

In either case, the four tools the server exposes (`list_deals`, `get_deal`, `list_contacts`, `get_contact`) are what the skills call. The vendor stays hidden behind the standard tool names.

Then register with Hermes. The exact command depends on your Hermes version's config schema; consult `hermes config --help` or the dashboard at `hermes dashboard`.

### Notion Projects MCP

```bash
cd ../notion-projects-mcp
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export NOTION_TOKEN=secret_...
export NOTION_PROJECTS_DB_ID=...
export NOTION_TASKS_DB_ID=...
python server.py
```

Register with Hermes the same way.

---

## 7. Create the units list

```bash
cp examples/units.yml.example units.yml
$EDITOR units.yml
```

Fill in your real units (teams, accounts, product lines). The skills read from this file (or wherever you point them; the helper script `skills/weekly-business-digest/scripts/pull_context.py` shows the lookup path).

`units.yml` is gitignored by default so it stays out of the repo.

---

## 8. Configure memory

Decide whether you want Hermes's built-in memory (good for getting started) or an external provider like Honcho.

```bash
hermes memory setup
```

Follow the prompts. Built-in memory works locally. External providers persist across machines.

Then load per-unit facts into memory. The exact command depends on the active memory provider. For built-in memory, edit `~/.hermes/MEMORY.md` directly. For Honcho, use the provider's CLI or web UI.

A reasonable starting fact set per unit:

- Owner name
- Active work
- Banned topics
- Voice rules
- Recent successful examples

---

## 9. Schedule the cron jobs

```bash
# Weekly business digest, Monday 7am
hermes cron create --skill weekly-business-digest \
  "Every Monday at 7am, run the weekly-business-digest skill for all active units. \
   Post each note to the unit's configured Slack channel."

# Morning radar, daily 9am
hermes cron create --skill morning-radar \
  "Every day at 9am, pull mentions from the last 24 hours, rank by tier, post to #radar."

# Weekly retro prep, Friday 4pm
hermes cron create --skill weekly-retro-prep \
  "Every Friday at 4pm, build the weekly retro doc and post to #leadership."
```

Confirm:

```bash
hermes cron list
```

For the event-triggered skills (lead enrichment, content drafting, output QA), see [../examples/cron-commands.md](../examples/cron-commands.md) for the two recommended patterns.

---

## 10. Iterate inside Claude Code

```bash
cd ~/ai-native-company-stack
claude
```

When a skill's output is off (wrong voice, missing context, bad structure), open Claude Code, point it at the relevant `SKILL.md` file, describe what changed, and Claude will edit the skill. Save, and Hermes will use the updated skill on the next run.

You can also test a skill in isolation from Claude Code by running:

```bash
hermes chat -s weekly-business-digest -q "Run for unit growth_team, but only show me the draft. Do not post to Slack."
```

This is the fast loop. Edit → test → repeat.

---

## Troubleshooting

### "hermes: command not found"
The installer adds Hermes to PATH but you may need to start a new shell or run `source ~/.bashrc` / `source ~/.zshrc`.

### Skill not appearing in `hermes skills list`
Confirm the symlink exists:

```bash
ls -la ~/.hermes/skills/
```

If the symlinks aren't there, re-run `./install.sh` from the repo root.

### Slack messages aren't sending
Check the gateway status:

```bash
hermes gateway
```

If the gateway isn't running, start it:

```bash
hermes gateway start
```

(Exact subcommand may vary; consult `hermes gateway --help` for the current syntax.)

### MCP server cannot reach Pipedrive / Notion
- Verify the API keys are set in the environment of the process running the MCP server.
- Check the MCP server's stderr for HTTP errors.
- Confirm the Notion integration has been shared with the relevant databases.
