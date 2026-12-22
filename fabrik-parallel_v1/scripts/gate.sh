#!/bin/bash
# Fabrik parallel: führt ein Gate aus, gibt EINE Zeile aus und legt die volle Ausgabe in ein Log.
#   gate.sh voll    -- <kommando …>    höchstens eines gleichzeitig im ganzen Repo; wartet
#   gate.sh schnell -- <kommando …>    ohne Warteschlange
# Aus dem Ordner aufrufen, der geprüft wird. Ergebnis steht auch in .fabrik/gate-status,
# zusammen mit dem Werkstand: Ändert sich danach Code, gilt das Ergebnis nicht mehr.
# Wartezeit für «voll»: FABRIK_GATE_WARTEN Sekunden (Vorgabe 3600).
set -uo pipefail
. "$(cd "$(dirname "$0")" && pwd -P)/lib.sh"
ART="${1:-}"; case "$ART" in voll|schnell) ;; *) abbruch "gate.sh voll|schnell -- <kommando>";; esac
[ "${2:-}" = "--" ] && [ $# -ge 3 ] || abbruch "gate.sh $ART -- <kommando>"; shift 2
cd "$(git rev-parse --show-toplevel)" || exit 1
mkdir -p .fabrik; LOG="$PWD/.fabrik/gate-$ART.log"
if [ "$ART" = voll ]; then
  S="$(cd "$(git rev-parse --git-common-dir)" && pwd)/fabrik-gate.lock"; rest="${FABRIK_GATE_WARTEN:-3600}"
  until mkdir "$S" 2>/dev/null; do
    p="$(cat "$S/pid" 2>/dev/null || true)"
    if [ -n "$p" ] && ! kill -0 "$p" 2>/dev/null; then   # Besitzer lebt nicht mehr
      mv "$S" "$S.alt.$$" 2>/dev/null && rm -rf "$S.alt.$$"; continue; fi
    [ "$rest" -gt 0 ] || { echo "GATE BESETZT seit ${FABRIK_GATE_WARTEN:-3600}s durch $(cat "$S/ort" 2>/dev/null)"; exit 75; }
    sleep 2; rest=$((rest-2))
  done
  echo $$ > "$S/pid"; echo "$PWD" > "$S/ort"; trap 'rm -rf "$S"' EXIT; trap 'exit 130' INT TERM
fi
vor="$(werkstand .)"; t0=$(date +%s)
"$@" > "$LOG" 2>&1; rc=$?
nach="$(werkstand .)"; dauer=$(( $(date +%s) - t0 ))
if [ $rc -ne 0 ]; then erg="ROT($rc)"; elif [ "$vor" != "$nach" ]; then erg="UNGUELTIG(Dateien-waehrend-des-Laufs-geaendert)"; rc=1; else erg="GRUEN"; fi
echo "$ART $erg $nach ${dauer}s" > .fabrik/gate-status
echo "GATE $ART $erg · ${dauer}s · Stand $(echo "$nach" | cut -c1-10) · Log $LOG ($(wc -l < "$LOG" | tr -d ' ') Zeilen)"
exit $rc
