#!/bin/bash
# Fabrik parallel: findet Entscheide, die in einer Änderung stecken und leicht untergehen.
#   signale.sh <WORKTREE-ID>    prüft die uncommittete Arbeit gegen HEAD; wt-pruefen.sh ruft es auf
# Sucht: Abhängigkeiten, Datenmigrationen, CI-Konfiguration, gelöschte Dateien und Tests,
# neu übersprungene oder allein laufende Tests. Eine Zeile je Fund, mit «gemeldet», wenn der
# Bericht des Workers den Pfad nennt, sonst «NICHT GEMELDET». Ein Fund ist kein Fehler.
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd -P)/lib.sh"
WT="$(worktree_von "${1:?Worktree-ID fehlt}")"; [ -n "$WT" ] || abbruch "kein Worktree $1"
BERICHT="$WT/.fabrik/berichte/$(cat "$WT/.fabrik/ticket").md"
melde() { # <art> <pfad>
  local wie="NICHT GEMELDET"
  if [ -f "$BERICHT" ] && grep -qF -- "$2" "$BERICHT"; then wie="gemeldet"; fi
  echo "  SIGNAL $1: $2 · $wie"
}
ist_test() { case "/$1" in */test/*|*/tests/*|*/__tests__/*|*/spec/*|*/test_*|*_test.*|*.test.*|*.spec.*|*Test.*|*Tests.*) return 0;; esac; return 1; }
MARKE='(\.|\b)(only|skip)\(|\b(xit|xdescribe|fit|fdescribe)\(|@(pytest\.mark\.(skip|xfail)|unittest\.skip|Disabled|Ignore)|\bpytest\.skip\(|\bt\.Skip|#\[ignore'
AEND="$( { git -C "$WT" -c core.quotePath=false diff --name-status --no-renames HEAD
  git -C "$WT" -c core.quotePath=false ls-files --others --exclude-standard | sed 's/^/A	/'; } | sort -u)"
while IFS='	' read -r art p; do
  [ -n "$p" ] || continue; case "$p" in .fabrik/*) continue;; esac
  if [ "$art" = D ]; then if ist_test "$p"; then melde "Test gelöscht" "$p"; else melde "Datei gelöscht" "$p"; fi; continue; fi
  case "/$p" in
    */package.json|*/requirements*.txt|*/pyproject.toml|*/Pipfile|*/go.mod|*/Cargo.toml|*/Gemfile|*/composer.json|*/pom.xml|*/build.gradle*|*/*.csproj|*/pubspec.yaml|*/Package.swift)
      melde "Abhängigkeiten" "$p";;
    */migrations/*|*/migration/*|*/migrate/*|*/*.sql|*/schema.prisma|*/schema.rb) melde "Datenmigration" "$p";;
    */.github/workflows/*|*/.gitlab-ci.yml|*/Jenkinsfile|*/.circleci/*) melde "CI-Konfiguration" "$p";;
  esac
  ist_test "$p" || continue
  if [ "$(git -C "$WT" ls-files -- "$p")" ]; then neu="$(git -C "$WT" diff HEAD -- "$p" | grep '^+' || true)"; else neu="$(cat "$WT/$p")"; fi
  if echo "$neu" | grep -Eq "$MARKE"; then melde "Test übersprungen oder allein" "$p"; fi
done <<LISTE
$AEND
LISTE
