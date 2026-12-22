#!/bin/bash
# Installiert den Skill «fabrik-parallel» und seine sechs Rollen auf dieser Instanz.
# Aufruf aus dem entpackten Skill-Ordner:  bash scripts/installieren.sh [--projekt <pfad>]
#   ohne Option: Skill nach ~/.claude/skills/fabrik-parallel, Rollen nach ~/.claude/agents (alle Projekte)
#   --projekt <pfad>: Rollen zusätzlich nach <pfad>/.claude/agents (nur dieses Projekt)
set -euo pipefail
QUELLE="$(cd "$(dirname "$0")/.." && pwd)"
ZIEL="$HOME/.claude/skills/fabrik-parallel"
if [ "$QUELLE" != "$ZIEL" ]; then mkdir -p "$ZIEL"; cp -r "$QUELLE"/. "$ZIEL"/; fi
mkdir -p "$HOME/.claude/agents"; cp "$ZIEL"/agents/fabrik-*.md "$HOME/.claude/agents/"
if [ "${1:-}" = "--projekt" ] && [ -n "${2:-}" ]; then mkdir -p "$2/.claude/agents"; cp "$ZIEL"/agents/fabrik-*.md "$2/.claude/agents/"; echo "Rollen auch in $2/.claude/agents"; fi
chmod +x "$ZIEL"/scripts/*.sh "$ZIEL"/scripts/*.py
python3 -c "" 2>/dev/null || echo "HINWEIS: python3 fehlt. Sperre und Messung sind damit aus; wt-pruefen.sh prüft weiterhin nachträglich."
echo "Installiert: $ZIEL · Rollen: $(ls "$HOME/.claude/agents" | grep -c '^fabrik-') in ~/.claude/agents"
echo "Wirksam ab der nächsten Sitzung (Skills und Agenten werden beim Start geladen)."
