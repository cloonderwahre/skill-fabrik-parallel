#!/bin/bash
# Fabrik parallel: führt Tests aus, gibt am Ende EINE Ergebniszeile aus und legt die volle Ausgabe in ein Log.
#   gate.sh voll|schnell|test|abnahme [--neu] -- <kommando …>
# Alle Arten teilen sich die Plätze des Repos. Erklärung und Projektwerte: lauf.py.
# Das Ergebnis von voll und schnell steht in .fabrik/gate-status, zusammen mit dem Werkstand:
# Ändert sich danach Code, gilt es nicht mehr.
command -v python3 >/dev/null || { echo "ABBRUCH: gate.sh braucht python3" >&2; exit 1; }
exec python3 "$(cd "$(dirname "$0")" && pwd -P)/lauf.py" gate "$@"
