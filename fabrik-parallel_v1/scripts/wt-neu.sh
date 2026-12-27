#!/bin/bash
# Fabrik parallel: Worktree für ein Ticket oder eine Bahn anlegen.
#   wt-neu.sh <TICKET-ID> [basis=main] [worktree-ordner=../<projekt>-wt]
#   wt-neu.sh --weiter <WORKTREE-ID> <TICKET-ID>   nächstes Ticket derselben Bahn laden
#
# Das Ticket wird aus dem Hauptbaum (.fabrik/tickets/<ID>.md) in den Worktree VERSCHOBEN.
# Ab dann gibt es genau eine gültige Fassung; Nachträge kommen dorthin. Mit dem Merge
# kehrt es in den Hauptbaum zurück.
#
# Liest (falls vorhanden) im Hauptbaum, ein Pfad je Zeile, # für Kommentare:
#   .fabrik/worktree-links   wird verknüpft (nur lesen / gross); auch «ziel -> /absolute/quelle»
#   .fabrik/worktree-copies  wird kopiert (Läufe schreiben hinein)
# Ende 75 = der Rechner trägt gerade keine weitere Bahn (lauf.py frei); FABRIK_TROTZDEM=1 übergeht das.
set -euo pipefail
HIER="$(cd "$(dirname "$0")" && pwd -P)"; . "$HIER/lib.sh"

gueltig() { case "$1" in ''|-*|.*|*[!A-Za-z0-9._-]*) abbruch "ungültige ID «$1» (erlaubt: Buchstaben, Ziffern, . _ -)";; esac; }

pruefe_ticket() { # <id>
  [ -f "$HAUPT/.fabrik/tickets/$1.md" ] || abbruch "Ticket fehlt: $HAUPT/.fabrik/tickets/$1.md"
  [ -n "$(writeset_aus "$HAUPT/.fabrik/tickets/$1.md")" ] || abbruch "Ticket $1 hat kein Write-Set"
}

lade_ticket() { # <id>
  local von="$HAUPT/.fabrik/tickets/$1.md" nach="$WT/.fabrik/tickets/$1.md"
  mkdir -p "$WT/.fabrik/tickets" "$WT/.fabrik/berichte" "$WT/.fabrik/abnahme"
  cp "$von" "$nach"; cmp -s "$von" "$nach" || abbruch "Ticket liess sich nicht übertragen"
  if git -C "$HAUPT" ls-files --error-unmatch ".fabrik/tickets/$1.md" >/dev/null 2>&1; then
    git -C "$HAUPT" checkout -q HEAD -- ".fabrik/tickets/$1.md"   # versioniert: Hauptbaum sauber halten
  else rm "$von"; fi
  writeset_aus "$nach" > "$WT/.fabrik/writeset"
  echo "$1" > "$WT/.fabrik/ticket"; echo "$1" >> "$WT/.fabrik/bahn"
  git -C "$WT" rev-parse HEAD > "$WT/.fabrik/basis"
  rm -f "$WT/.fabrik/gate-status" "$WT"/.fabrik/gate-gruen-*.json
}

melde() { echo "$1 $WT · Ticket $2 · Zweig $(git -C "$WT" rev-parse --abbrev-ref HEAD) · Basis $(git -C "$WT" rev-parse --short HEAD) · Write-Set $(wc -l < "$WT/.fabrik/writeset" | tr -d ' ') · Platz $(cat "$WT/.fabrik/platz")"; }

HAUPT="$(hauptbaum)"

if [ "${1:-}" = "--weiter" ]; then
  gueltig "${2:-}"; gueltig "${3:-}"
  WT="$(worktree_von "$2")"; [ -n "$WT" ] || abbruch "kein Worktree $2"
  pruefe_ticket "$3"
  [ -z "$(git -C "$WT" status --porcelain --untracked-files=all | grep -v ' \.fabrik/' || true)" ] ||
    abbruch "Worktree $2 enthält uncommittete Arbeit; voriges Ticket zuerst abnehmen und committen"
  "$HIER/lauf.py" stopp "$WT"   # Dev-Server des vorigen Tickets
  lade_ticket "$3"; melde WEITER "$3"; exit 0
fi

ID="${1:-}"; gueltig "$ID"; BASIS="${2:-main}"
WTDIR="${3:-$(dirname "$HAUPT")/$(basename "$HAUPT")-wt}"
ZWEIG="$(echo "$ID" | tr '[:upper:]' '[:lower:]')"
pruefe_ticket "$ID"
[ -z "$(git -C "$HAUPT" status --porcelain --untracked-files=all | grep -v ' \.fabrik/' || true)" ] || abbruch "Hauptbaum nicht sauber"
[ -z "$(worktree_von "$ID")" ] || abbruch "Worktree $ID gibt es schon"

# Läuft schon eine Bahn, startet die nächste nur, wenn der Rechner sie trägt.
offen=0; while IFS= read -r w; do [ ! -f "$w/.fabrik/ticket" ] || offen=1; done <<LISTE
$(git worktree list --porcelain | sed -n 's/^worktree //p' | sed 1d)
LISTE
if [ $offen = 1 ] && [ -z "${FABRIK_TROTZDEM:-}" ]; then
  "$HIER/lauf.py" frei || { echo "WARTET $ID: zuerst eine offene Bahn abschliessen" >&2; exit 75; }
fi

# Lokal ausschliessen (nicht versioniert, gilt für alle Worktrees): Arbeitsdateien der
# Fabrik und verknüpfte Pfade. Ohne Schrägstrich am Ende, weil «data/» in .gitignore
# auf eine Verknüpfung namens data nicht passt.
AUS="$(cd "$HAUPT" && cd "$(git rev-parse --git-common-dir)" && pwd)/info/exclude"
mkdir -p "$(dirname "$AUS")"; touch "$AUS"
[ -z "$(tail -c1 "$AUS")" ] || echo >> "$AUS"
ausschliessen() { grep -qxF -- "$1" "$AUS" || echo "$1" >> "$AUS"; }
ausschliessen '/.fabrik/*'; ausschliessen '!/.fabrik/tickets/'

mkdir -p "$WTDIR"; WTDIR="$(cd "$WTDIR" && pwd -P)"; WT="$WTDIR/$ID"
git -C "$HAUPT" worktree add -q -b "$ZWEIG" "$WT" "$BASIS"
mkdir -p "$WT/.fabrik"; ln -sfn "$HIER" "$WT/.fabrik/bin"

uebernehme() { # <links|copies> <zeile>
  local z="$2" ziel quelle
  case "$z" in *' -> '*) ziel="${z%% -> *}"; quelle="${z##* -> }";; *) ziel="$z"; quelle="$HAUPT/$z";; esac
  ziel="${ziel%/}"; quelle="${quelle%/}"
  [ -e "$quelle" ] || { echo "  (fehlt, übersprungen: $quelle)"; return 0; }
  [ -z "$(git -C "$HAUPT" ls-files -- "$ziel" | head -1)" ] || { echo "  (versioniert, übersprungen: $ziel)"; return 0; }
  ausschliessen "/$ziel"
  mkdir -p "$(dirname "$WT/$ziel")"; [ -e "$WT/$ziel" ] && return 0
  if [ "$1" = links ]; then ln -s "$quelle" "$WT/$ziel"; else cp -R "$quelle" "$WT/$ziel"; fi
}
for art in links copies; do
  liste="$HAUPT/.fabrik/worktree-$art"; [ -f "$liste" ] || continue
  while IFS= read -r z || [ -n "$z" ]; do case "$z" in ''|\#*) ;; *) uebernehme "$art" "$z";; esac; done < "$liste"
done

# Platznummer: kleinste freie Zahl, für eigene Ports, Datenbanken und Temp-Ordner je Worktree.
belegt=" $(git worktree list --porcelain | sed -n 's/^worktree //p' | while IFS= read -r w; do cat "$w/.fabrik/platz" 2>/dev/null || true; done | tr '\n' ' ')"
n=1; while case "$belegt" in *" $n "*) true;; *) false;; esac; do n=$((n+1)); done
echo "$n" > "$WT/.fabrik/platz"

lade_ticket "$ID"; melde WORKTREE "$ID"
