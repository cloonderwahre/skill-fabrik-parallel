#!/usr/bin/env python3
"""Fabrik parallel: startet Tests und Dienste so, dass der Rechner nicht überlastet wird.

  gate.sh ART -- <kommando …>     (ruft «lauf.py gate» auf; im Ordner aufrufen, der geprüft wird)
     voll      ganzes Gate; läuft allein. Ergebnis in .fabrik/gate-status
     schnell   schnelles Gate; belegt einen Platz. Ergebnis in .fabrik/gate-status
     test      einzelne Tests beim Bauen; belegt einen Platz, zählt nicht als Gate
     abnahme   Tests des Prüfers; wie test, das Log ist für Umsetzer nicht einsehbar
     --neu     (nach ART) auch dann laufen lassen, wenn ein grünes Ergebnis zum selben Stand vorliegt
  lauf.py dienst -- <kommando …>  Dev-Server oder Ähnliches im Hintergrund starten
  lauf.py stopp [worktree]        alle so gestarteten Dienste eines Worktrees beenden
  lauf.py frei                    reicht der Rechner für eine weitere Bahn? (Ende 0 = ja, 75 = nein)

Werte je Projekt in .fabrik/last.conf im Hauptbaum, NAME=WERT je Zeile; FABRIK_<NAME> in der Umgebung geht vor:
  PLAETZE=2            gleichzeitige Testläufe ausser «voll»
  KERNE=               Kerne für alle Tests zusammen (Vorgabe: alle minus einen)
  WIEDERVERWENDEN=ja   nein, wenn das Gate von etwas abhängt, das nicht im Ordner liegt (Datenbank, Netz)
  RAM_JE_BAHN_MB=700   Bedarf einer Bahn ohne ihre Tests
  RAM_RESERVE_MB=      bleibt immer frei (Vorgabe: ein Zehntel, mindestens 1024)
  GATE_WARTEN=3600     höchste Wartezeit auf einen Platz in Sekunden
Geschrieben für macOS und Linux (Python 3.8+); erprobt nur auf Linux.
"""
import fcntl
import hashlib
import json
import os
import re
import select
import shutil
import signal
import subprocess
import sys
import time
from datetime import datetime

HIER = os.path.dirname(os.path.realpath(__file__))
MAX_PLAETZE = 8
GUELTIG_SEKUNDEN = 2 * 3600
SPALTEN = ["zeit", "worktree", "ticket", "art", "ergebnis", "wartezeit", "dauer", "cpu", "ram_mb", "prozesse"]
# Reine Zwischenspeicher: Ihr Inhalt entscheidet nicht über das Ergebnis.
SPEICHER = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
# Installierte Abhängigkeiten: zu gross zum Durchlaufen; diese Einträge ändern sich bei jeder Installation.
PAKETE = {"node_modules": (".", ".package-lock.json", ".modules.yaml", ".yarn-integrity", ".yarn-state.yml"),
          ".venv": (".", "pyvenv.cfg", "lib/*/site-packages"), "venv": (".", "pyvenv.cfg", "lib/*/site-packages")}
FLUECHTIG = re.compile(r"^(CLAUDE|FABRIK_|TERM|SSH_|XDG_|ITERM|VSCODE|__)|^(PWD|OLDPWD|SHLVL|_|COLUMNS|LINES|TMPDIR|"
                       r"WINDOWID|SECURITYSESSIONID|COLORTERM|AI_AGENT|TRACEPARENT)$")


def ausgabe(*befehl, cwd=None):
    r = subprocess.run(befehl, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, universal_newlines=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def abbruch(text):
    print("ABBRUCH: " + text, file=sys.stderr)
    sys.exit(1)


def baeume():
    return [z[9:] for z in ausgabe("git", "worktree", "list", "--porcelain").split("\n") if z.startswith("worktree ")]


def lies(pfad, sonst=""):
    try:
        with open(pfad, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return sonst


def wert(name, vorgabe, haupt):
    w = os.environ.get("FABRIK_" + name)
    if w is None:
        for zeile in lies(os.path.join(haupt, ".fabrik", "last.conf")).split("\n"):
            n, _, v = zeile.split("#")[0].partition("=")
            if n.strip() == name:
                w = v.strip()
    if not w:
        return vorgabe
    if isinstance(vorgabe, int):
        if not w.isdigit():
            abbruch(f"{name}={w}: ganze Zahl verlangt")
        return int(w)
    return w


def kerne(haupt):
    da = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 2
    return max(1, wert("KERNE", max(1, da - 1), haupt))


def plaetze(haupt):
    return max(1, min(MAX_PLAETZE, kerne(haupt), wert("PLAETZE", 2, haupt)))


# --- Prozessgruppen -------------------------------------------------------------------------

def prozesse():
    """pid -> (Eltern, Gruppe, RAM in KB)"""
    aus = {}
    for z in ausgabe("ps", "-axo", "pid=,ppid=,pgid=,rss=").split("\n"):
        w = z.split()
        if len(w) == 4:
            aus[int(w[0])] = (int(w[1]), int(w[2]), int(w[3]))
    return aus


def ram_mb(gruppe, alle):
    """RAM der Gruppe samt Nachkommen, die eine eigene Gruppe eröffnet haben. Geteilte Seiten zählen mehrfach."""
    drin = {p for p, (_, g, _) in alle.items() if g == gruppe}
    neu = True
    while neu:
        neu = {p for p, (e, _, _) in alle.items() if e in drin and p not in drin}
        drin |= neu
    return sum(alle[p][2] for p in drin) // 1024


def startzeit(pid):
    return " ".join(ausgabe("ps", "-o", "lstart=", "-p", str(pid)).split())


def beende(gruppe, seit=None):
    """Beendet eine selbst gestartete Prozessgruppe. «seit» schützt davor, eine fremde Gruppe zu treffen,
    falls das System die Nummer inzwischen neu vergeben hat."""
    if seit is not None:
        jetzt = startzeit(gruppe)
        if jetzt and jetzt != seit:
            return
    for sig, warten in ((signal.SIGTERM, 5), (signal.SIGKILL, 1)):
        try:
            os.killpg(gruppe, sig)
        except (ProcessLookupError, PermissionError):
            return
        ende = time.time() + warten
        while time.time() < ende:
            try:
                os.waitpid(-gruppe, os.WNOHANG)  # eigene beendete Kinder austragen
            except ChildProcessError:
                pass
            try:
                os.killpg(gruppe, 0)
            except (ProcessLookupError, PermissionError):
                return
            time.sleep(0.05)


# --- Plätze ---------------------------------------------------------------------------------

def platz_ordner():
    return os.path.join(os.path.realpath(ausgabe("git", "rev-parse", "--git-common-dir")), "fabrik-plaetze")


class Plaetze:
    """Sperren über flock: Das System gibt sie frei, sobald der Besitzer endet, auch nach einem Abbruch.
    Wer wartet, hält das Tor. Darum überholt ein schnelles Gate kein wartendes volles."""

    def __init__(self, zahl, alle, warten, verlassen):
        self.ordner, self.zahl, self.alle = platz_ordner(), MAX_PLAETZE if alle else zahl, alle
        self.ende, self.verlassen, self.offen = time.time() + warten, verlassen, []
        os.makedirs(self.ordner, exist_ok=True)

    def versuch(self, name):
        f = open(os.path.join(self.ordner, name), "a+", encoding="utf-8")
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return f
        except OSError:
            f.close()
            return None

    def geduld(self):
        if self.verlassen(0.2):
            sys.exit(130)
        if time.time() > self.ende:
            print("GATE BESETZT: kein freier Platz in der erlaubten Wartezeit. Später nochmals starten.")
            sys.exit(75)

    def nimm(self):
        while True:
            tor = self.versuch("tor")
            if tor:
                break
            self.geduld()
        frei = [str(i) for i in range(self.zahl)]
        while frei and (self.alle or not self.offen):
            for name in list(frei):
                f = self.versuch(name)
                if f:
                    self.aufraeumen(f)
                    self.offen.append(f)
                    frei.remove(name)
                    if not self.alle:
                        break
            if frei and (self.alle or not self.offen):
                self.geduld()
        tor.close()

    @staticmethod
    def aufraeumen(f):
        """Ein Eintrag in einem freien Platz stammt von einem abgewürgten Lauf: Reste beenden."""
        f.seek(0)
        w = f.read().strip().split("\t")
        if len(w) == 2 and w[0].isdigit():
            beende(int(w[0]), w[1])
        f.truncate(0)

    def merke(self, text):
        f = self.offen[0]
        f.truncate(0)
        f.write(text)
        f.flush()


# --- Gate -----------------------------------------------------------------------------------

def werkstand(ordner):
    s = ausgabe("bash", "-c", '. "$1/lib.sh"; werkstand "$2"', "bash", HIER, ordner)
    return s or abbruch("Werkstand liess sich nicht bestimmen")


def umgebung(top, befehl):
    """Prüfsumme über das, was git nicht sieht: ignorierte Dateien, Abhängigkeiten, Werkzeuge, Umgebungsvariablen.
    None, wenn es zu viel ist; dann wird nichts wiederverwendet."""
    h, zahl = hashlib.sha256(), 0

    def eintrag(p):
        try:
            s = os.stat(p)
            h.update(f"{p}\0{s.st_size}\0{s.st_mtime_ns}\0{s.st_ino}\n".encode("utf-8", "surrogateescape"))
        except OSError:
            h.update(f"{p}\0fehlt\n".encode("utf-8", "surrogateescape"))

    def pakete(ordner, marken):
        import glob
        for m in marken:
            for p in sorted(glob.glob(os.path.join(glob.escape(ordner), m))) or [os.path.join(ordner, m)]:
                eintrag(p)

    liste = subprocess.run(["git", "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--directory"],
                           cwd=top, stdout=subprocess.PIPE).stdout.decode("utf-8", "surrogateescape")
    for rel in sorted(x.rstrip("/") for x in liste.split("\0") if x):
        name, p = os.path.basename(rel), os.path.join(top, rel)
        if rel.split("/")[0] == ".fabrik" or name in SPEICHER:
            continue
        if name in PAKETE:
            pakete(p, PAKETE[name])
            continue
        eintrag(p)
        for ordner, unter, dateien in os.walk(p, followlinks=False):
            for u in [u for u in unter if u in PAKETE]:
                pakete(os.path.join(ordner, u), PAKETE[u])
            for v in [os.path.join(ordner, u) for u in unter if os.path.islink(os.path.join(ordner, u))]:
                return None  # Verknüpfung in einem ignorierten Ordner: Inhalt nicht überblickbar
            unter[:] = sorted(u for u in unter if u not in PAKETE and u not in SPEICHER)
            for d in sorted(dateien):
                eintrag(os.path.join(ordner, d))
                zahl += 1
                if zahl > 20000:
                    return None
    for w in sorted({os.path.basename(x) for x in re.findall(r"[\w./-]+", " ".join(befehl))} | {"node", "python3"}):
        p = shutil.which(w)
        if p:
            eintrag(os.path.realpath(p))
    for n in sorted(os.environ):
        if not FLUECHTIG.search(n):
            h.update(f"{n}={os.environ[n]}\n".encode("utf-8", "surrogateescape"))
    return h.hexdigest()


def begrenzt(n):
    """Umgebung, in der die Testwerkzeuge höchstens n Prozesse starten. Eigene Angaben gehen vor.
    Jest kennt keine Variable: im Kommando --maxWorkers=$FABRIK_KERNE setzen."""
    env = dict(os.environ, FABRIK_KERNE=str(n), FABRIK_IM_LAUF="1")
    for name in ("VITEST_MAX_WORKERS", "PYTEST_XDIST_AUTO_NUM_WORKERS", "CARGO_BUILD_JOBS", "RUST_TEST_THREADS"):
        env.setdefault(name, str(n))
    return env


def starte(befehl, env, log, vorher=None):
    # Ohne Tastatur (stdin leer) bleibt kein Werkzeug wartend stehen; eigene Gruppe, damit alles endet.
    return subprocess.Popen(befehl, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                            start_new_session=True, preexec_fn=vorher)


def notiere(haupt, zeile):
    ziel = os.path.join(haupt, ".fabrik", "last.tsv")
    kopf = "" if os.path.exists(ziel) else "\t".join(SPALTEN) + "\n"
    with open(ziel, "a", encoding="utf-8") as f:
        f.write(kopf + "\t".join(str(x) for x in zeile) + "\n")


def gate(args):
    hilfe = "gate.sh voll|schnell|test|abnahme [--neu] -- <kommando>"
    art = args.pop(0) if args else ""
    neu = args[:1] == ["--neu"]
    args = args[1:] if neu else args
    if art not in ("voll", "schnell", "test", "abnahme") or args[:1] != ["--"] or len(args) < 2:
        abbruch(hilfe)
    befehl, zaehlt = args[1:], art in ("voll", "schnell")
    if os.environ.get("FABRIK_IM_LAUF"):  # Gate im Gate: Der Platz ist schon belegt.
        os.execvp(befehl[0], befehl)
    top = ausgabe("git", "rev-parse", "--show-toplevel") or abbruch("kein Git-Ordner")
    haupt = baeume()[0]
    if zaehlt:
        os.chdir(top)
    ordner = os.path.join(top, ".fabrik", "abnahme" if art == "abnahme" else "")
    os.makedirs(ordner, exist_ok=True)
    os.makedirs(os.path.join(haupt, ".fabrik"), exist_ok=True)
    log = os.path.join(ordner, f"gate-{art}.log" if zaehlt else f"{art}-{os.getpid()}.log")
    merk = os.path.join(top, ".fabrik", f"gate-gruen-{art}.json")
    status = os.path.join(top, ".fabrik", "gate-status")
    wieder = zaehlt and wert("WIEDERVERWENDEN", "ja", haupt) == "ja"

    if wieder and not neu:
        try:
            m = json.loads(lies(merk))
        except ValueError:
            m = {}
        if m.get("befehl") == befehl and 0 <= time.time() - m["zeit"] < GUELTIG_SEKUNDEN and m["ort"] == top:
            stand = werkstand(".")
            if m["stand"] == stand and m["umgebung"] == umgebung(top, befehl):
                with open(status, "w", encoding="utf-8") as f:
                    f.write(f"{art} GRUEN {stand} {m['dauer']}s\n")
                print(f"GATE {art} GRUEN · wiederverwendet, gelaufen um {time.strftime('%H:%M', time.localtime(m['zeit']))}"
                      f" · Stand {stand[:10]} · Log {log}")
                return 0

    # Ein Aufseher ausserhalb der Reichweite eines Abbruchs führt den Lauf. Endet dieser Prozess, aus welchem
    # Grund auch immer, schliesst sich die Leitung, und der Aufseher beendet die Tests.
    lesen, halten = os.pipe()
    sys.stdout.flush()
    kind = os.fork()
    if kind:
        os.close(lesen)
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        _, st = os.waitpid(kind, 0)
        return 128 + os.WTERMSIG(st) if os.WIFSIGNALED(st) else os.WEXITSTATUS(st)
    os.close(halten)
    os.setsid()
    signal.signal(signal.SIGINT, signal.default_int_handler)

    def verlassen(sekunden):
        return bool(select.select([lesen], [], [], sekunden)[0])

    t0, zahl = time.time(), plaetze(haupt)
    p = Plaetze(zahl, art == "voll", wert("GATE_WARTEN", 3600, haupt), verlassen)
    p.nimm()
    gewartet = int(time.time() - t0)
    n = kerne(haupt) if art == "voll" else max(1, kerne(haupt) // zahl)
    vor = werkstand(".") if zaehlt else ""
    if zaehlt and os.path.exists(merk):
        os.remove(merk)
    t0 = time.time()
    with open(log, "wb") as f:
        try:
            lauf = starte(befehl, begrenzt(n), f, lambda: os.nice(10))
        except OSError as e:
            abbruch(f"{befehl[0]}: {e.strerror}")
    p.merke(f"{lauf.pid}\t{startzeit(lauf.pid)}")
    spitze, naechste = 0, 0
    while True:
        pid, st, verbrauch = os.wait4(lauf.pid, os.WNOHANG)
        if pid:
            break
        if time.time() >= naechste:
            spitze, naechste = max(spitze, ram_mb(lauf.pid, prozesse())), time.time() + 1
        if verlassen(0.1):
            beende(lauf.pid)
            return 130
    dauer = int(time.time() - t0)
    beende(lauf.pid)  # was der Lauf zurückgelassen hat
    p.merke("")
    rc = 128 + os.WTERMSIG(st) if os.WIFSIGNALED(st) else os.WEXITSTATUS(st)
    nach = werkstand(".") if zaehlt else ""
    erg = "GRUEN"
    if rc:
        erg = f"ROT({rc})"
    elif vor != nach:
        erg, rc = "UNGUELTIG(Dateien-waehrend-des-Laufs-geaendert)", 1
    cpu = int(verbrauch.ru_utime + verbrauch.ru_stime)
    notiere(haupt, [datetime.now().astimezone().isoformat(timespec="seconds"), os.path.basename(top),
                    lies(os.path.join(top, ".fabrik", "ticket"), "-"), art, erg.split("(")[0], gewartet, dauer, cpu, spitze, n])
    with open(log, "rb") as f:
        zeilen = f.read().decode("utf-8", "replace").splitlines()
    if zaehlt:
        with open(status, "w", encoding="utf-8") as f:
            f.write(f"{art} {erg} {nach} {dauer}s\n")
        if erg == "GRUEN" and wieder:
            u = umgebung(top, befehl)
            if u:
                with open(merk, "w", encoding="utf-8") as f:
                    json.dump({"befehl": befehl, "ort": top, "stand": nach, "umgebung": u, "zeit": time.time(), "dauer": dauer}, f)
    else:
        print("\n".join(z[:300] for z in zeilen[-25:]))
        alt = sorted((os.path.join(ordner, x) for x in os.listdir(ordner) if re.match(art + r"-\d+\.log$", x)), key=os.path.getmtime)
        for x in alt[:-10]:
            os.remove(x)
    print(f"{'GATE' if zaehlt else 'LAUF'} {art} {erg} · {dauer}s (gewartet {gewartet}s) · RAM {spitze} MB · "
          + (f"Stand {nach[:10]} · " if zaehlt else "") + f"Log {log} ({len(zeilen)} Zeilen)")
    return rc


# --- Dienste --------------------------------------------------------------------------------

def dienst(args):
    if args[:1] != ["--"] or len(args) < 2:
        abbruch("lauf.py dienst -- <kommando>")
    top = ausgabe("git", "rev-parse", "--show-toplevel") or abbruch("kein Git-Ordner")
    os.makedirs(os.path.join(top, ".fabrik"), exist_ok=True)
    log = os.path.join(top, ".fabrik", f"dienst-{os.getpid()}.log")
    with open(log, "wb") as f:
        try:
            p = starte(args[1:], dict(os.environ), f)
        except OSError as e:
            abbruch(f"{args[1]}: {e.strerror}")
    with open(os.path.join(top, ".fabrik", "dienste"), "a", encoding="utf-8") as f:
        f.write(f"{p.pid}\t{startzeit(p.pid)}\n")
    print(f"DIENST {p.pid} gestartet · Log {log} · beenden: .fabrik/bin/lauf.py stopp")
    return 0


def stopp(args):
    top = args[0] if args else ausgabe("git", "rev-parse", "--show-toplevel") or abbruch("kein Git-Ordner")
    liste = os.path.join(top, ".fabrik", "dienste")
    for zeile in lies(liste).split("\n"):
        nummer, _, seit = zeile.partition("\t")
        if nummer.isdigit():
            beende(int(nummer), seit)
    if os.path.exists(liste):
        os.remove(liste)
    return 0


# --- Reicht der Rechner? --------------------------------------------------------------------

def speicher():
    """(gesamt, verfügbar) in MB, None wenn nicht feststellbar"""
    m = dict(re.findall(r"^(\w+):\s+(\d+) kB", lies("/proc/meminfo"), re.M))
    if "MemAvailable" in m:
        return int(m["MemTotal"]) // 1024, int(m["MemAvailable"]) // 1024
    gesamt = ausgabe("sysctl", "-n", "hw.memsize") if shutil.which("sysctl") else ""
    if gesamt.isdigit() and shutil.which("memory_pressure"):
        anteil = re.search(r"free percentage:\s*(\d+)%", ausgabe("memory_pressure", "-Q"))
        if anteil:
            g = int(gesamt) // 1024 ** 2
            return g, g * int(anteil.group(1)) // 100
    return None


def messungen(haupt):
    for z in lies(os.path.join(haupt, ".fabrik", "last.tsv")).split("\n"):
        w = z.split("\t")
        if len(w) == len(SPALTEN) and w[0] != "zeit":
            yield dict(zip(SPALTEN, w))


def frei(_):
    haupt = baeume()[0] if baeume() else abbruch("kein Git-Ordner")
    m, zahl = list(messungen(haupt))[-50:], plaetze(haupt)
    grenze = time.time() - 3600
    frisch = [r for r in m if datetime.fromisoformat(r["zeit"]).timestamp() > grenze][-10:]
    wartet, laeuft = (sum(int(r[s]) for r in frisch) for s in ("wartezeit", "dauer"))
    if len(frisch) >= 5 and wartet > laeuft:
        print(f"BAHN NEIN · Die letzten {len(frisch)} Testläufe warteten zusammen {wartet}s und liefen {laeuft}s. "
              "Eine weitere Bahn macht es nicht schneller.")
        return 75
    s = speicher()
    if not s:
        print("BAHN JA · freies RAM nicht feststellbar, höchstens vier Bahnen")
        return 0
    # Was die Tests höchstens brauchen werden, abzüglich dessen, was gerade laufende schon belegen.
    voll = max([int(r["ram_mb"]) for r in m if r["art"] == "voll"], default=0)
    andere = max([int(r["ram_mb"]) for r in m if r["art"] != "voll"], default=0) * zahl
    ordner, alle = platz_ordner(), prozesse()
    belegt = sum(ram_mb(int(g), alle) for g in (lies(os.path.join(ordner, str(i))).split("\t")[0] for i in range(MAX_PLAETZE)) if g.isdigit())
    tests = max(0, max(voll, andere) - belegt)
    noetig = wert("RAM_JE_BAHN_MB", 700, haupt) + tests + wert("RAM_RESERVE_MB", max(1024, s[0] // 10), haupt)
    ja = s[1] >= noetig
    print(f"BAHN {'JA' if ja else 'NEIN'} · RAM verfügbar {s[1]} MB, nötig {noetig} MB (davon Tests {tests} MB"
          + ("" if m else ", noch nicht gemessen") + ")")
    return 0 if ja else 75


if __name__ == "__main__":
    was = {"gate": gate, "dienst": dienst, "stopp": stopp, "frei": frei}.get((sys.argv[1:] or [""])[0])
    sys.exit(was(sys.argv[2:]) if was else abbruch("lauf.py gate|dienst|stopp|frei"))
