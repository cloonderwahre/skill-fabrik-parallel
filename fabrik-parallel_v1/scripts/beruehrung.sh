#!/bin/bash
# Fabrik parallel: vergleicht die Write-Sets von Tickets paarweise (nur Ebene 1, Quelltext).
#   beruehrung.sh <ticket.md> <ticket.md> [...]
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
done
treffer=0; a=1
while [ $a -lt $i ]; do b=$((a+1)); while [ $b -le $i ]; do
  g=""
  while IFS= read -r x; do while IFS= read -r y; do
    if deckt "$x" "$y" || deckt "$y" "$x"; then g="$g $y"; fi
  done < "$T/$b"; done < "$T/$a"
  if [ -n "$g" ]; then treffer=1; echo "SERIELL $(cat "$T/$a.name") + $(cat "$T/$b.name"):$g"; fi
  b=$((b+1)); done; a=$((a+1)); done
sort "$T"/[0-9]* 2>/dev/null | uniq -c | awk '$1>=3 && NF==2 {print "NABE " $2 " (in " $1 " Tickets): eigenes Fundament-Ticket erwägen"}'
[ $treffer -eq 0 ] && { echo "KEINE ÜBERSCHNEIDUNG der Write-Sets ($i Tickets) – Ebenen 2 bis 5 noch prüfen"; exit 0; }
exit 3
