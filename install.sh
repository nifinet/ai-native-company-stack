#!/usr/bin/env bash
# Bootstrap script for the ai-native-company-stack repo.
# Installs the six skills into your local Hermes skills directory and
# prints the cron commands you can run to schedule them.

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"
SKILLS_DEST="$HERMES_HOME/skills"

if ! command -v hermes >/dev/null 2>&1; then
  echo "Hermes is not on your PATH."
  echo "Install it with:"
  echo "  curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash"
  exit 1
fi

if ! command -v claude >/dev/null 2>&1; then
  echo "Claude Code is not on your PATH."
  echo "Install it with:"
  echo "  curl -fsSL https://claude.ai/install.sh | bash"
  exit 1
fi

mkdir -p "$SKILLS_DEST"

echo "Linking skills into $SKILLS_DEST"
for skill_dir in "$REPO_DIR"/skills/*/; do
  skill_name=$(basename "$skill_dir")
  target="$SKILLS_DEST/$skill_name"
  if [ -e "$target" ]; then
    echo "  - $skill_name (already present, skipping)"
  else
    ln -s "$skill_dir" "$target"
    echo "  - $skill_name linked"
  fi
done

echo ""
echo "Skills installed. Next steps:"
echo ""
echo "  1. Connect Hermes to Slack (or your platform of choice):"
echo "     hermes gateway setup"
echo ""
echo "  2. Configure memory backend if you want external storage:"
echo "     hermes memory setup"
echo ""
echo "  3. Schedule the skills you want to run. See:"
echo "     examples/cron-commands.md"
echo ""
echo "  4. Set up the MCP servers if you need CRM or project-tracker access. See:"
echo "     mcp-servers/pipedrive-mcp/README.md"
echo "     mcp-servers/notion-projects-mcp/README.md"
echo ""
echo "  5. Open Claude Code in this repo to iterate on the skills:"
echo "     claude"
