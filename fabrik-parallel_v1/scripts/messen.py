#!/usr/bin/env python3
"""Fabrik parallel: misst je Agentenlauf Modell, Tokens und Dauer.

  messen.py             als Stop-Hook der Rollen: liest das Protokoll des Agenten und
                        hängt eine Zeile an .fabrik/messung.tsv im Hauptbaum an
  messen.py bericht     Auswertung je Ticket, im Projekt aufrufen

Wird ein Agent fortgesetzt, entsteht eine weitere Zeile mit den Summen seit Beginn; die
Auswertung nimmt je Agent die letzte. Misst nur, hält nie etwas an.
"""
import json
import os
import re
import subprocess
import sys
from collections import OrderedDict
from datetime import datetime

SPALTEN = ["zeit", "ticket", "rolle", "modell", "effort", "eingabe", "cache_neu", "cache_gelesen",
           "ausgabe", "sekunden", "agent", "sitzung"]
BAUER = ("fabrik-umsetzer", "fabrik-spezialist")


def hauptbaum(cwd):
    aus = subprocess.run(["git", "-C", cwd, "worktree", "list", "--porcelain"], capture_output=True, text=True).stdout
    return aus.split("\n", 1)[0].replace("worktree ", "", 1) if aus else None


def lies(pfad):
    """Summen über ein Protokoll. Eine Antwort steht dort auf mehreren Zeilen; jede zählt einmal."""
    nutzung, zeiten, modell, auftrag = {}, [], "", ""
    with open(pfad, encoding="utf-8") as f:
        for zeile in f:
            try:
                d = json.loads(zeile)
            except ValueError:
                continue
            if d.get("timestamp"):
                zeiten.append(d["timestamp"])
            m = d.get("message") or {}
            if d.get("type") == "user" and not auftrag:
                auftrag = m["content"] if isinstance(m.get("content"), str) else json.dumps(m.get("content"), ensure_ascii=False)
            if d.get("type") == "assistant" and m.get("usage") and m.get("model") != "<synthetic>":
                nutzung[m.get("id")] = m["usage"]
                modell = m.get("model") or modell
    felder = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
    summen = [sum(u.get(k) or 0 for u in nutzung.values()) for k in felder]
    t = [datetime.fromisoformat(z.replace("Z", "+00:00")) for z in (min(zeiten), max(zeiten))] if zeiten else None
    return summen, int((t[1] - t[0]).total_seconds()) if t else 0, modell, auftrag


def erfassen():
    e = json.load(sys.stdin)
    agent, sitzung = e.get("agent_id", ""), e.get("transcript_path", "")
    protokoll = e.get("agent_transcript_path") or os.path.join(sitzung[:-6], "subagents", f"agent-{agent}.jsonl")
    haupt = hauptbaum(e.get("cwd") or os.getcwd())
    if not haupt or not os.path.isfile(protokoll):
        return
    summen, sekunden, modell, auftrag = lies(protokoll)
    # Ein Auftrag mit mehreren Tickets (Ticketprobe, Bahnführer) gehört keinem einzelnen.
    ids = list(OrderedDict.fromkeys(re.findall(r"\.fabrik/tickets/([A-Za-z0-9._-]+)\.md", auftrag)))
    ticket = ids[0] if len(ids) == 1 else "-"
    zeile = [datetime.now().astimezone().isoformat(timespec="seconds"), ticket, e.get("agent_type", "?"), modell or "?",
             (e.get("effort") or {}).get("level", "?"), *summen, sekunden, agent, sitzung]
    ziel = os.path.join(haupt, ".fabrik", "messung.tsv")
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    kopf = "" if os.path.exists(ziel) else "\t".join(SPALTEN) + "\n"
    with open(ziel, "a", encoding="utf-8") as f:
        f.write(kopf + "\t".join(str(x) for x in zeile) + "\n")


def k(n):
    return f"{n / 1000:.0f}k" if n < 1e6 else f"{n / 1e6:.1f}M"


def last():
    """Testläufe aus .fabrik/last.tsv (geschrieben von lauf.py), je Art."""
    quelle = os.path.join(hauptbaum(os.getcwd()) or ".", ".fabrik", "last.tsv")
    if not os.path.isfile(quelle):
        return
    arten = OrderedDict()
    with open(quelle, encoding="utf-8") as f:
        for zeile in f:
            w = zeile.rstrip("\n").split("\t")
            if len(w) == 10 and w[0] != "zeit":
                arten.setdefault(w[3], []).append([int(x) for x in w[5:9]])
    print("\nTestläufe:\nArt | Läufe | gewartet | gelaufen | CPU-Zeit | RAM-Spitze\n---|---|---|---|---|---")
    for art, rs in arten.items():
        warten, dauer, cpu, ram = zip(*rs)
        print(f"{art} | {len(rs)} | {sum(warten)} s | {sum(dauer)} s | {sum(cpu)} s | {max(ram)} MB")


def bericht():
    quelle = os.path.join(hauptbaum(os.getcwd()) or ".", ".fabrik", "messung.tsv")
    if not os.path.isfile(quelle):
        sys.exit("noch keine Messung: " + quelle)
    laeufe, zahl = OrderedDict(), {}
    with open(quelle, encoding="utf-8") as f:
        for zeile in f:
            w = zeile.rstrip("\n").split("\t")
            if len(w) != len(SPALTEN) or w[0] == "zeit":
                continue
            r = dict(zip(SPALTEN, w))
            laeufe[r["agent"]] = r
            zahl[r["agent"]] = zahl.get(r["agent"], 0) + 1
    tickets = OrderedDict()
    for r in laeufe.values():
        tickets.setdefault(r["ticket"], []).append(r)
    print("Ticket | Läufe | Nacharbeit | Eingabe neu | Cache gelesen | Ausgabe | Agentenzeit")
    print("---|---|---|---|---|---|---")

    def reihe(name, rs, nacharbeit):
        s = {x: sum(int(r[x]) for r in rs) for x in SPALTEN[5:10]}
        print(f"{name} | {len(rs)} | {nacharbeit} | {k(s['eingabe'] + s['cache_neu'])} | {k(s['cache_gelesen'])} | "
              f"{k(s['ausgabe'])} | {s['sekunden'] // 60} min")

    for t, rs in tickets.items():
        # Nacharbeit: jeder Bau-Lauf nach dem ersten, ob fortgesetzt oder frisch begonnen.
        bau = sum(zahl[r["agent"]] for r in rs if r["rolle"] in BAUER)
        reihe("ohne einzelnes Ticket" if t == "-" else t, rs, "–" if t == "-" else max(0, bau - 1))
    print("\nNach Rolle:")
    rollen = OrderedDict()
    for r in laeufe.values():
        rollen.setdefault(f"{r['rolle']} ({r['modell']}, {r['effort']})", []).append(r)
    for name, rs in rollen.items():
        reihe(name, rs, "–")
    last()
    for s in sorted({r["sitzung"] for r in laeufe.values() if os.path.isfile(r["sitzung"])}):
        (ein, neu, alt, aus), _, modell, _ = lies(s)
        print(f"\nLead, ganze Sitzung ({modell}): Eingabe neu {k(ein + neu)}, Cache gelesen {k(alt)}, Ausgabe {k(aus)}")


if __name__ == "__main__":
    bericht() if sys.argv[1:] == ["bericht"] else erfassen()
