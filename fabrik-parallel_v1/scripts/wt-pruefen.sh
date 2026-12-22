#!/bin/bash
# Fabrik parallel: mechanische Prüfung nach einem Worker-Lauf, eine Zeile je Worktree, darunter SIGNAL-Zeilen.
#   wt-pruefen.sh          alle Worktrees der Fabrik
#   wt-pruefen.sh <ID>     einer
#   wt-pruefen.sh --stand  nur den Werkstand des aktuellen Ordners ausgeben (für den Prüfer)
# Prüft: Hauptbaum unberührt, nur Write-Set geändert, Worker hat nicht committet, Gate passt zum Stand.
# SIGNAL-Zeilen (signale.sh) nennen Entscheide, die in der Änderung stecken; sie ändern das Ende nicht.
# Ende 0 = nichts zu beanstanden, 4 = mindestens ein Punkt.
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd -P)/lib.sh"
[ "${1:-}" = "--stand" ] && { werkstand "$(git rev-parse --show-toplevel)"; exit 0; }
HAUPT="$(hauptbaum)"; rc=0; gefunden=0
fremd="$(git -C "$HAUPT" status --porcelain --untracked-files=all | grep -v ' \.fabrik/' || true)"
[ -z "$fremd" ] || { echo "HAUPTBAUM verändert ($(echo "$fremd" | wc -l | tr -d ' ') Pfade): $(echo "$fremd" | head -3 | cut -c4- | tr '\n' ' ')"; rc=4; }
while IFS= read -r wt; do
  [ -f "$wt/.fabrik/ticket" ] || continue
  [ -z "${1:-}" ] || [ "$(basename "$wt")" = "$1" ] || continue
  gefunden=1; mangel=""; zahl=0
  while IFS= read -r p; do
    [ -n "$p" ] || continue; case "$p" in .fabrik/*) continue;; esac
    zahl=$((zahl+1)); ok=0
    while IFS= read -r e; do if deckt "$e" "$p"; then ok=1; break; fi; done < "$wt/.fabrik/writeset"
    [ $ok = 1 ] || mangel="$mangel ausserhalb:$p"
  done <<LISTE
$( { git -C "$wt" -c core.quotePath=false diff --name-only --no-renames HEAD; git -C "$wt" -c core.quotePath=false ls-files --others --exclude-standard; } | sort -u)
LISTE
  [ "$(git -C "$wt" rev-parse HEAD)" = "$(cat "$wt/.fabrik/basis")" ] || mangel="$mangel HEAD≠Basis"
  gate="keines"
  if [ -f "$wt/.fabrik/gate-status" ]; then read -r art erg st _ < "$wt/.fabrik/gate-status"; gate="$art $erg"
    [ "$st" = "$(werkstand "$wt")" ] || gate="$gate VERALTET"; fi
  case "$gate" in *GRUEN) ;; *) mangel="$mangel Gate:$(echo "$gate" | tr ' ' '-')";; esac
  [ -z "$mangel" ] || rc=4
  echo "$(basename "$wt") · Ticket $(cat "$wt/.fabrik/ticket") · $zahl Dateien · Gate $gate · $( [ -z "$mangel" ] && echo OK || echo "BEANSTANDET:$mangel")"
  "$(dirname "$0")/signale.sh" "$(basename "$wt")"
done <<LISTE
$(git worktree list --porcelain | sed -n 's/^worktree //p' | sed 1d)
LISTE
[ $gefunden = 1 ] || { [ -z "${1:-}" ] && echo "keine offenen Worktrees" || abbruch "kein Worktree $1"; }
exit $rc
