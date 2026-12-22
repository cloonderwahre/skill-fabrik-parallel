#!/usr/bin/env python3
"""Fabrik parallel: Sperre für die Rollen (PreToolUse-Hook, siehe agents/*.md).

  sperre.py schreiben   Umsetzer, Spezialist: nur Write-Set und Bericht; git nur lesend;
                        Prüffälle und Verdikte bleiben unsichtbar
  sperre.py pruefen     Prüfer: git nur lesend; der Bericht des Workers bleibt unsichtbar
  sperre.py lesen       Aufklärer, Kundschafter: git nur lesend
  sperre.py bahn        Bahnführer: darf committen, nicht mergen, pushen oder verwerfen

Ende 2 = gesperrt (Grund auf stderr, der Agent liest ihn), 0 = keine Einwände.
Kein Sicherheitskäfig: Die Sperre fängt Versehen ab. Was ein Skript oder eine Umleitung
schreibt, sieht sie nicht; das findet danach wt-pruefen.sh. Fällt sie aus, läuft die
Arbeit weiter, und wt-pruefen.sh bleibt das Netz.
"""
import fnmatch
import json
import os
import re
import shlex
import subprocess
import sys

VERBOTEN = {"add", "am", "checkout", "cherry-pick", "clean", "commit", "merge", "mv", "pull", "push",
            "rebase", "reset", "restore", "revert", "rm", "stash", "switch", "update-ref"}
BAHN_ERLAUBT = {"add", "commit"}
MIT_WERT = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
VERDECKT = {
    "schreiben": (re.compile(r"\.fabrik/(prueffaelle|abnahme)\b"),
                  "Prüffälle und Verdikte sind für Umsetzer nicht einsehbar. Massgebend ist das Ticket."),
    "pruefen": (re.compile(r"\.fabrik/berichte\b"),
                "Der Bericht des Workers ist für die blinde Abnahme nicht einsehbar. Massgebend sind Ticket und Werk."),
}


def sperren(grund):
    print("FABRIK-SPERRE: " + grund, file=sys.stderr)
    sys.exit(2)


def git(ordner, *args):
    r = subprocess.run(["git", "-C", ordner, *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def repo(ordner):
    """Gemeinsamer .git-Ordner; für alle Worktrees eines Repos derselbe Wert."""
    while not os.path.isdir(ordner) and ordner != os.path.dirname(ordner):
        ordner = os.path.dirname(ordner)
    rc, aus = git(ordner, "rev-parse", "--git-common-dir")
    return os.path.realpath(os.path.join(ordner, aus)) if rc == 0 else None


def pruefe_verdeckt(text, rolle):
    muster, grund = VERDECKT.get(rolle, (None, ""))
    if muster and muster.search(text):
        sperren(grund)


def deckt(eintrag, pfad):
    if eintrag.endswith("/") and pfad.startswith(eintrag):
        return True
    return fnmatch.fnmatchcase(pfad, eintrag)


def pruefe_schreiben(pfad, cwd):
    pfad = os.path.normpath(os.path.join(cwd, pfad))
    # Der Worktree wird am Pfad selbst gesucht, ohne Verknüpfungen aufzulösen: Ein
    # verknüpfter Ordner gehört so zum Worktree und unterliegt dessen Write-Set.
    wt = os.path.dirname(pfad)
    while not os.path.isfile(os.path.join(wt, ".fabrik", "writeset")):
        if wt == os.path.dirname(wt):
            return pruefe_ausserhalb(pfad, cwd)
        wt = os.path.dirname(wt)
    rel = os.path.relpath(pfad, wt)
    if rel.startswith(".fabrik/berichte/"):
        return
    if rel.startswith(".fabrik/"):
        sperren(f"{rel} gehört dem Lead. Eigene Notizen nur an den Scratch-Ort oder in den Bericht.")
    if git(wt, "rev-parse", "-q", "--verify", "MERGE_HEAD")[0] == 0:
        return  # Zusammenführung: Konflikte liegen auch ausserhalb des Write-Sets
    with open(os.path.join(wt, ".fabrik", "writeset"), encoding="utf-8") as f:
        eintraege = [z.strip() for z in f if z.strip()]
    if not any(deckt(e, rel) for e in eintraege):
        sperren(f"{rel} steht nicht im Write-Set ({', '.join(eintraege[:8])}). Nicht umgehen: "
                "arbeite fertig, was davon nicht abhängt, und melde NEEDS_CONTEXT mit genau diesem Pfad.")


def pruefe_ausserhalb(pfad, cwd):
    if repo(os.path.dirname(pfad)) is None or repo(os.path.dirname(pfad)) != repo(cwd):
        return  # Scratch oder fremder Ordner
    ordner = os.path.dirname(pfad)
    while not os.path.isdir(ordner):
        ordner = os.path.dirname(ordner)
    if "/.fabrik/" not in pfad and git(ordner, "check-ignore", "-q", pfad)[0] == 0:
        return  # nicht versioniert: Scratch-Ort oder freigegebener gemeinsamer Zustand
    sperren(f"{pfad} liegt im Hauptbaum. Schreib im Worktree aus deinem Auftrag, mit absolutem Pfad.")


def befehle(text):
    """Zerlegt eine Kommandozeile in einzelne Befehle (Wortlisten)."""
    text = re.sub(r"<<-?\s*(['\"]?)(\w+)\1(.*?)\n.*?\n\s*\2(?=\n|$)", r"\3", text, flags=re.S)
    text = text.replace("\\\n", " ")
    lexer = shlex.shlex(text, posix=True, punctuation_chars=";&|()<>\n")
    lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
    try:
        woerter = list(lexer)
    except ValueError:  # z. B. ein Apostroph in einem Kommentar
        woerter = [w for w in re.split(r"([;&|()\n]+)|\s+", text) if w]
    satz = []
    for w in woerter:
        if w and set(w) <= set(";&|()\n"):
            yield satz
            satz = []
        else:
            satz.append(w)
    yield satz


def git_schreibt(rest):
    if not rest:
        return False
    sub, args = rest[0], rest[1:]
    if sub == "stash":
        return not args or args[0] not in ("list", "show")
    if sub == "worktree":
        return bool(args) and args[0] != "list"
    if sub == "branch":
        return any(re.match(r"-[dDmMcCf]|--(delete|move|force|copy)", a) for a in args)
    return sub in VERBOTEN


def pruefe_bash(text, cwd, rolle):
    pruefe_verdeckt(text, rolle)
    ort, heim = cwd, repo(cwd)
    wegwerf = re.search(r"\bmktemp\b|\bgit\s+(init|clone)\b", text)
    for b in befehle(text):
        while b and (re.match(r"\w+=", b[0]) or b[0] in ("command", "env", "sudo", "time", "then", "do", "else", "!", "{")):
            b = b[1:]
        if not b:
            continue
        if b[0] == "cd":
            ziel = os.path.expanduser(b[1]) if len(b) > 1 else "~"
            ort = None if "$" in ziel or "`" in ziel or ort is None and not os.path.isabs(ziel) else os.path.join(ort or "/", ziel)
            continue
        if os.path.basename(b[0]) != "git":
            continue
        i, hier = 1, ort
        while i < len(b) and b[i].startswith("-"):
            if b[i] == "-C" and i + 1 < len(b):
                hier = None if "$" in b[i + 1] else os.path.join(hier or cwd, os.path.expanduser(b[i + 1]))
            i += 2 if b[i] in MIT_WERT else 1
        rest = b[i:]
        if not git_schreibt(rest) or rolle == "bahn" and rest[0] in BAHN_ERLAUBT:
            continue
        # Eigene Wegwerf-Repos am Scratch-Ort sind frei; bei unbekanntem Ort zählt der Anschein.
        if hier is None and wegwerf or hier is not None and repo(hier) != heim:
            continue
        wer = {"schreiben": "Dein Werk ist der uncommittete Diff; committet wird nach der Abnahme.",
               "lesen": "Deine Rolle verändert nichts am Repo.",
               "pruefen": "Deine Rolle verändert nichts am Repo.",
               "bahn": "Mergen, pushen und verwerfen ist Sache des Leads."}[rolle]
        sperren(f"«git {rest[0]}» ist hier nicht erlaubt. {wer} Alten Stand lesen: git show <basis>:<pfad>.")


def main():
    rolle = sys.argv[1]
    e = json.load(sys.stdin)
    cwd, werkzeug, ein = e.get("cwd") or os.getcwd(), e.get("tool_name", ""), e.get("tool_input") or {}
    if werkzeug == "Bash":
        pruefe_bash(ein.get("command", ""), cwd, rolle)
        return
    pfad = ein.get("file_path") or ein.get("notebook_path") or ein.get("path") or ""
    if werkzeug in ("Read", "Grep", "Glob"):
        pruefe_verdeckt(pfad, rolle)
    elif rolle == "schreiben" and pfad:
        pruefe_schreiben(pfad, cwd)


if __name__ == "__main__":
    main()
