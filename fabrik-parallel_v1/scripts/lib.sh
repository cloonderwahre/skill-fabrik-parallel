# Fabrik parallel: gemeinsame Funktionen. Wird von den anderen Skripten eingebunden.
# Läuft mit bash 3.2 (macOS) und git >= 2.20.

abbruch() { echo "ABBRUCH: $*" >&2; exit 1; }

# Hauptbaum des Repos, egal aus welchem Worktree aufgerufen.
hauptbaum() { git worktree list --porcelain | sed -n '1s/^worktree //p'; }

# Pfad des Worktrees, dessen Ordner <ID> heisst (leer, wenn es ihn nicht gibt).
worktree_von() { git worktree list --porcelain | sed -n 's/^worktree //p' | sed 1d | grep "/$1\$" | head -1 || true; }

# Werkstand: Prüfsumme über den Inhalt eines Baums, ohne .fabrik/.
#   werkstand <ordner>            Arbeitsstand samt uncommitteter und neuer Dateien
#   werkstand <ordner> <commit>   Stand eines Commits
# Gleicher Inhalt ergibt denselben Wert, ob committet oder nicht. Der echte Index
# bleibt unberührt. So lassen sich Gate und Abnahme an einen Inhalt binden.
werkstand() (
  t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
  cd "$1" || exit 1
  idx="$(git rev-parse --git-path index)"
  if [ -n "${2:-}" ]; then export GIT_INDEX_FILE="$t/i"; git read-tree "$2" || exit 1
  else [ -f "$idx" ] && cp "$idx" "$t/i"; export GIT_INDEX_FILE="$t/i"; git add -A . >/dev/null 2>&1 || exit 1; fi
  git rm -r -q -f --cached --ignore-unmatch .fabrik >/dev/null || exit 1
  git write-tree
)

# Pfadliste aus einem Ticket: Zeilen nach «Write-Set:» oder «Liest:» bis zur nächsten Überschrift
# («Wort …:» am Zeilenanfang), ohne Aufzählungszeichen, Backticks und « (Bemerkung)».
pfade_aus() { # <überschrift> <ticket>
  awk -v kopf="$1:" '
    index($0, kopf) == 1 { an=1; $0=substr($0, length(kopf)+1); sub(/^[ \t]*/, ""); if ($0 == "") next; print; next }
    an && (/^nicht versioniert/ || /^[^ \t\/`-][^\/]*:/) { exit }
    an { print }' "$2" |
  sed -e 's/^[[:space:]]*//' -e 's/^[-*][[:space:]]\{1,\}//' -e 's/[[:space:]]\{1,\}(.*)[[:space:]]*$//' \
      -e 's/`//g' -e 's/[[:space:]]*$//' -e '/^$/d' -e '/^keine\.\{0,1\}$/d'
}
writeset_aus() { pfade_aus Write-Set "$1"; }

# Deckt ein Write-Set-Eintrag einen Pfad ab? Genauer Pfad, «ordner/» oder Muster mit *.
deckt() { # <eintrag> <pfad>
  case "$1" in */) case "$2" in "$1"*) return 0;; esac;; esac
  # shellcheck disable=SC2254
  case "$2" in $1) return 0;; esac
  return 1
}
