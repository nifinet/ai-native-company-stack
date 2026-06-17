# Verified Sources

Citation trail for every technical and quantitative claim in the ai-native-company-stack `article.md` and the rest of this repo. Refreshed 2026-06.

---

## Hermes Agent

| Claim | Source | Verified |
|---|---|---|
| Hermes Agent is open source under the MIT license | [github.com/NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) | YES |
| Built by Nous Research | [hermes-agent.nousresearch.com](https://hermes-agent.nousresearch.com/) | YES |
| Current version v0.13.0 "The Tenacity Release" (May 7, 2026) | GitHub README | YES |
| Install command (Linux/macOS/WSL2/Termux) | GitHub README | YES: `curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh \| bash` |
| Install command (Windows PowerShell, beta) | GitHub README | YES: `irm https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.ps1 \| iex` |
| Config directory on macOS/Linux is `~/.hermes` | GitHub README | YES |
| Config directory on Windows is `%LOCALAPPDATA%\hermes` | GitHub README | YES |
| Supported platforms: Telegram, Discord, Slack, WhatsApp, Signal, CLI | GitHub README + hermes-agent.org | YES |
| Terminal backends: local, Docker, SSH, Singularity, Modal, Daytona, Vercel Sandbox (7 total) | GitHub README | YES |
| Built-in cron scheduler | Multiple sources | YES |
| FTS5 cross-session memory recall with LLM summarization | hermes-agent.nousresearch.com | YES |
| Honcho dialectic user modeling | hermes-agent.nousresearch.com | YES |
| MCP integration | hermes-agent.nousresearch.com | YES |
| LLM providers: Nous Portal, OpenRouter, OpenAI, local vLLM, custom APIs | GitHub README | YES |
| Skills use the [agentskills.io](https://agentskills.io) open standard | hermes-agent.nousresearch.com | YES |

### Hermes CLI commands (verified)

From [hermes-agent.nousresearch.com/docs/reference/cli-commands](https://hermes-agent.nousresearch.com/docs/reference/cli-commands) and GitHub README:

```
hermes                    # interactive CLI
hermes model              # choose LLM provider/model
hermes tools              # configure enabled tools
hermes config set         # set individual values
hermes gateway            # start messaging gateway
hermes gateway setup      # interactive messaging-platform setup
hermes setup              # full setup wizard
hermes update             # update to latest version
hermes doctor             # diagnose issues
hermes dashboard          # web UI for config

hermes skills browse|search|install|list|update|uninstall

hermes cron create [--skill <name>] "<prompt>"
hermes cron list|edit|remove|run|pause|resume

hermes chat -s <skill> -q "<prompt>"

hermes memory setup|status|off

hermes slack manifest --write
hermes whatsapp
hermes auth

hermes profile create <name>
hermes claw migrate
```

Commands NOT in the verified surface (do not appear in the docs as of 2026-05-13):
- `hermes register <file>`: does not exist; use `hermes skills install` instead
- `hermes cron sync`: does not exist
- `hermes run --skill ... --platform ...`: does not exist; use `hermes chat -s <skill>`
- `hermes memory archive`, `hermes memory purge`: provider-specific subcommands, not core CLI

---

## Claude Code

| Claim | Source | Verified |
|---|---|---|
| Native install command (macOS/Linux/WSL) | [code.claude.com/docs/en/overview](https://code.claude.com/docs/en/overview) | YES: `curl -fsSL https://claude.ai/install.sh \| bash` |
| Native install command (Windows PowerShell) | Same | YES: `irm https://claude.ai/install.ps1 \| iex` |
| Native install command (Windows CMD) | Same | YES: `curl -fsSL https://claude.ai/install.cmd -o install.cmd && install.cmd && del install.cmd` |
| Homebrew install | Same | YES: `brew install --cask claude-code` |
| WinGet install | Same | YES: `winget install Anthropic.ClaudeCode` |
| Linux package managers (apt, dnf, apk) supported | Same | YES |
| Routines run on Anthropic-managed infra, work when computer is off, support GitHub event triggers | Same | YES |
| Desktop scheduled tasks run locally | Same | YES |
| `/loop` repeats a prompt within a CLI session | Same | YES |
| Claude Code supports skills using agentskills.io spec | [agentskills.io](https://agentskills.io) implementations showcase | YES |
| MCP integration: Slack, Google Drive, Jira, custom servers | Same | YES |

---

## agentskills.io spec (the skill format both tools share)

From [agentskills.io/specification](https://agentskills.io/specification):

- A skill is a **directory**, not a single file
- Required files: `SKILL.md` (with YAML frontmatter + markdown body)
- Optional directories: `scripts/`, `references/`, `assets/`
- Required frontmatter fields: `name` (max 64 chars, lowercase + hyphens, must match parent dir name), `description` (max 1024 chars)
- Optional frontmatter fields: `license`, `compatibility`, `metadata` (arbitrary k/v), `allowed-tools` (experimental)
- The standard was originally developed by Anthropic and released as open
- Progressive disclosure: metadata loaded at startup, full SKILL.md loaded on activation, scripts/references loaded on demand

**Fields NOT in the spec** (and NOT used by this repo's skills):
- `trigger:`: schedules are set via `hermes cron create`, not in frontmatter
- `platforms:`: delivery channels are set via cron jobs or gateway config
- `memory:`: memory namespaces are configured at the Hermes level
- `retry:`, `self_improvement:`, `on_failure:`: these were guesses in an earlier draft; not part of the spec

---

## Operating figures in `article.md`

The article's operating figures (14 agents, about $400 a month in API calls, the agent named Sara, and the codebase story of contributors going from ten to seventy) are the author's own first-party public statements about how Sortlist runs its agent fleet.

---

## Updating this file

When you add a new claim to any document in this repo, add a row here with the source and verification status. When a source updates (e.g. Hermes ships a new CLI command), update the relevant row rather than letting the doc drift.

Run this grep periodically to catch unsourced numeric or technical claims:

```bash
grep -rEn "\b(100|200|300|400|500|600|700|800|900|1000)K\b|\bv?[0-9]+\.[0-9]+\.[0-9]+\b" article.md docs/ skills/
```

Match each result against a source row here. If you find a claim without a source, either source it, soften it, or remove it.
