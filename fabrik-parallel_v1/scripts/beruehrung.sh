#!/bin/bash
# Fabrik parallel: vergleicht Write-Sets und Lese-Pfade («Liest:») von Tickets paarweise.
#   beruehrung.sh <ticket.md> <ticket.md> [...]
# SERIELL: beide ändern dasselbe. LIEST: eines baut auf einer Datei auf, die das andere ändert.
# Findet keine abgeleiteten Erwartungen, gemeinsamen Zustände oder fachlichen
# Abhängigkeiten; dafür ist der Aufklärer da. Ende 0 = keine Überschneidung, 3 = Überschneidung.
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd -P)/lib.sh"
[ $# -ge 2 ] || abbruch "mindestens zwei Ticket-Dateien angeben"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
i=0; for f in "$@"; do
  [ -f "$f" ] || abbruch "fehlt: $f"
  i=$((i+1)); writeset_aus "$f" > "$T/$i"; basename "$f" .md > "$T/$i.name"
  [ -s "$T/$i" ] || abbruch "kein Write-Set in $f"
  grep -q "^Liest:" "$f" || echo "HINWEIS $(basename "$f" .md): kein «Liest:»; Lese-Abhängigkeiten ungeprüft"
  pfade_aus Liest "$f" > "$T/$i.liest"
done
gemeinsam() { # <liste> <liste>: Einträge der zweiten, die sich mit der ersten überschneiden
  while IFS= read -r x; do while IFS= read -r y; do
    if deckt "$x" "$y" || deckt "$y" "$x"; then printf ' %s' "$y"; fi
  done < "$2"; done < "$1"
}
liest() { # <leser> <schreiber>
  local g; g="$(gemeinsam "$T/$2" "$T/$1.liest")"; [ -n "$g" ] || return 0
  treffer=1; echo "LIEST $(cat "$T/$1.name") baut auf $(cat "$T/$2.name") auf:$g – nacheinander, oder Schnittstelle vorher festschreiben"
}
treffer=0; a=1
while [ $a -lt $i ]; do b=$((a+1)); while [ $b -le $i ]; do
  g="$(gemeinsam "$T/$a" "$T/$b")"
  if [ -n "$g" ]; then treffer=1; echo "SERIELL $(cat "$T/$a.name") + $(cat "$T/$b.name"):$g"
  else liest $a $b; liest $b $a; fi
  b=$((b+1)); done; a=$((a+1)); done
j=1; while [ $j -le $i ]; do cat "$T/$j"; j=$((j+1)); done | sort | uniq -c | awk '$1>=3 && NF==2 {print "NABE " $2 " (in " $1 " Tickets): eigenes Fundament-Ticket erwägen"}'
[ $treffer -eq 0 ] && { echo "KEINE ÜBERSCHNEIDUNG ($i Tickets) – Ebenen 2 bis 5 noch prüfen"; exit 0; }
exit 3
