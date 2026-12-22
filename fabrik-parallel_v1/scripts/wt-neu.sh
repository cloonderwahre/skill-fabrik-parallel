#!/bin/bash
# Fabrik parallel: legt einen Git-Worktree für ein Ticket an.
# Aufruf im Hauptbaum:  wt-neu.sh <TICKET-ID> [basis=main] [worktree-ordner=../<projekt>-wt]
# Liest (falls vorhanden) .fabrik/worktree-links  – ein Pfad je Zeile: wird verknüpft (nur lesen / gross)
#        und              .fabrik/worktree-copies – ein Pfad je Zeile: wird kopiert (Läufe schreiben hinein)
# Zeilen der Form  «ziel -> quelle»  verknüpfen <worktree>/ziel mit der absoluten quelle.
set -euo pipefail
ID="${1:?Ticket-ID fehlt}"; BASIS="${2:-main}"
HAUPT="$(git rev-parse --show-toplevel)"
WTDIR="${3:-$(dirname "$HAUPT")/$(basename "$HAUPT")-wt}"
ZWEIG="$(echo "$ID" | tr '[:upper:]' '[:lower:]')"
WT="$WTDIR/$ID"
if [ -n "$(git -C "$HAUPT" status --porcelain --untracked-files=all | grep -v '^?? \.fabrik/tickets/' || true)" ]; then
  echo "ABBRUCH: Hauptbaum nicht sauber" >&2; exit 1; fi
mkdir -p "$WTDIR"
git -C "$HAUPT" worktree add -q -b "$ZWEIG" "$WT" "$BASIS"
verknuepfe() { # $1 = Zeile
  local z="$1" ziel quelle
  case "$z" in *' -> '*) ziel="${z%% -> *}"; quelle="${z##* -> }";; *) ziel="$z"; quelle="$HAUPT/$z";; esac
  [ -e "$quelle" ] || { echo "  (fehlt, übersprungen: $quelle)"; return; }
  mkdir -p "$(dirname "$WT/$ziel")"; [ -e "$WT/$ziel" ] || ln -s "$quelle" "$WT/$ziel"
}
[ -f "$HAUPT/.fabrik/worktree-links" ] && while IFS= read -r z; do [ -z "$z" ] || [ "${z#\#}" != "$z" ] || verknuepfe "$z"; done < "$HAUPT/.fabrik/worktree-links"
[ -f "$HAUPT/.fabrik/worktree-copies" ] && while IFS= read -r z; do
  [ -z "$z" ] || [ "${z#\#}" != "$z" ] && continue
  [ -e "$HAUPT/$z" ] || { echo "  (fehlt, übersprungen: $z)"; continue; }
  mkdir -p "$(dirname "$WT/$z")"; [ -e "$WT/$z" ] || cp -r "$HAUPT/$z" "$WT/$z"
done < "$HAUPT/.fabrik/worktree-copies"
mkdir -p "$WT/.fabrik/tickets"; echo "$ID" > "$WT/.fabrik/ticket"
[ -f "$HAUPT/.fabrik/tickets/$ID.md" ] && cp "$HAUPT/.fabrik/tickets/$ID.md" "$WT/.fabrik/tickets/$ID.md"
if [ -f "$WT/.fabrik/tickets/$ID.md" ]; then
  sed -n '/^Write-Set:/,/^\(nicht versioniert\|Akzeptanzkriterien\|Vorgegebene Tests\)/p' "$WT/.fabrik/tickets/$ID.md" | sed '1d;$d' > "$WT/.fabrik/writeset" || true
fi
echo "WORKTREE $WT · Zweig $ZWEIG · Basis $(git -C "$WT" rev-parse --short HEAD) · Write-Set $( [ -f "$WT/.fabrik/writeset" ] && wc -l < "$WT/.fabrik/writeset" || echo 0 ) Zeilen"
