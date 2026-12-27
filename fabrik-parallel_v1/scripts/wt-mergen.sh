#!/bin/bash
# Fabrik parallel: bringt einen abgenommenen Worktree nach main, oder sagt in einer Zeile, was fehlt.
#   wt-mergen.sh <WORKTREE-ID> ["Merge-Text"] [zielzweig=main]
# Verlangt: Hauptbaum sauber und auf dem Zielzweig; Worktree committet; Zielzweig im Zweig enthalten;
# je Ticket der Bahn ein BESTÄTIGT… auf einem Stand dieses Zweigs; volles Gate grün auf genau dem
# Stand, der danach im Zielzweig liegt. Der Zielzweig ist dadurch nie rot und braucht kein zweites Gate.
# Räumt nichts weg; das Aufräumen steht in references/worktrees.md.
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd -P)/lib.sh"
ID="${1:?Worktree-ID fehlt}"; HAUPT="$(hauptbaum)"; ZIEL="${3:-main}"
WT="$(worktree_von "$ID")"; [ -n "$WT" ] || abbruch "kein Worktree $ID"
Z="$(git -C "$WT" rev-parse --abbrev-ref HEAD)"
fehlt() { echo "NICHT GEMERGT $ID: $*"; exit 5; }
[ "$(git -C "$HAUPT" rev-parse --abbrev-ref HEAD)" = "$ZIEL" ] || fehlt "Hauptbaum steht nicht auf $ZIEL"
[ -z "$(git -C "$HAUPT" status --porcelain --untracked-files=all | grep -v ' \.fabrik/' || true)" ] || fehlt "Hauptbaum nicht sauber"
[ -z "$(git -C "$WT" status --porcelain --untracked-files=all)" ] || fehlt "Worktree enthält Uncommittetes"
git -C "$WT" merge-base --is-ancestor "$ZIEL" HEAD || fehlt "$ZIEL ist weiter; zuerst $ZIEL in den Zweig mergen, dann Gate"
[ "$(git -C "$WT" rev-list --count "$ZIEL..HEAD")" -gt 0 ] || fehlt "Zweig enthält nichts Neues"
STAND="$(werkstand "$WT" HEAD)"
staende="$(git -C "$WT" rev-list "$ZIEL..HEAD" | while IFS= read -r c; do werkstand "$WT" "$c"; done)"
[ -s "$WT/.fabrik/bahn" ] || fehlt "kein Ticket geladen (wt-neu.sh --weiter)"
for t in $(sort -u "$WT/.fabrik/bahn"); do
  v="$WT/.fabrik/abnahme/$t.md"; [ -f "$v" ] || fehlt "keine Abnahme für $t"
  grep -Eq '^VERDIKT: BESTÄTIGT(_MIT_BEFUNDEN)?[[:space:]]*$' "$v" || fehlt "Verdikt für $t ist nicht BESTÄTIGT"
  s="$(sed -n 's/^STAND: *\([0-9a-f]*\).*/\1/p' "$v" | tail -1)"
  [ -n "$s" ] && echo "$staende" | grep -qx "$s" || fehlt "Abnahme von $t gilt einem anderen Stand; Nachprüfung nötig"
done
read -r art erg st _ < "$WT/.fabrik/gate-status" 2>/dev/null || fehlt "kein Gate gelaufen"
[ "$art $erg" = "voll GRUEN" ] || fehlt "Gate ist «$art $erg», verlangt ist «voll GRUEN»"
[ "$st" = "$STAND" ] || fehlt "volles Gate gilt einem anderen Stand; auf dem committeten Zweig wiederholen"
git -C "$HAUPT" merge -q --no-ff "$Z" -m "${2:-Merge $ID}" || { git -C "$HAUPT" merge --abort 2>/dev/null || true; fehlt "git merge gescheitert"; }
[ "$(werkstand "$HAUPT" HEAD)" = "$STAND" ] || { echo "ACHTUNG $ID: $ZIEL weicht vom geprüften Stand ab; volles Gate auf $ZIEL nötig"; exit 6; }
"$(dirname "$0")/lauf.py" stopp "$WT"   # Dev-Server der Bahn
TICKETS="$(sort -u "$WT/.fabrik/bahn" | tr '\n' ' ')"
# Bahn läuft vielleicht weiter: Zweig auf den Merge-Commit nachziehen, erledigte Tickets austragen.
git -C "$WT" merge -q --ff-only "$ZIEL"; cat "$WT/.fabrik/bahn" >> "$WT/.fabrik/bahn-gemergt"; : > "$WT/.fabrik/bahn"
echo "GEMERGT $ID → $ZIEL $(git -C "$HAUPT" rev-parse --short HEAD) · Inhalt gleich dem geprüften Stand · Tickets: $TICKETS"
