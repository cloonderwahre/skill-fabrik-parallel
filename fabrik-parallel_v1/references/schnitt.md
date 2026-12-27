# Schnitt: Tickets, Bahnen, Parallelität

Vor jedem Schnitt lesen. Reihenfolge: Zusammenhang, Fundament, Grösse, Berührung,
Zahl der Bahnen.

## 1 Nach Zusammenhang schneiden, nicht nach Dateien oder Tätigkeiten

- Zusammen gehört, was denselben Kontext braucht. Wer eine Funktion baut, schreibt auch
  ihre Tests und die zugehörige Doku. Nie «Ticket A: Code, Ticket B: Tests dazu».
- Schneide senkrecht: ein Ticket liefert ein beobachtbares Verhalten, nicht eine
  Schicht, die erst mit drei anderen etwas tut.
- Zwei Tickets, die dieselbe Entwurfsfrage beantworten müssten, sind falsch
  geschnitten. Die Frage beantwortest du im Plan, oder ein Ticket bekommt sie allein.
- **Widersprechen sich zwei Anforderungen**, werden sie nie parallel gebaut. Zuerst
  entscheiden, dann ein Ticket oder zwei nacheinander.

## 2 Fundament zuerst

Gemeinsame Typen, Schemas, Schnittstellen, Hilfsfunktionen und Dateien, die drei oder
mehr Tickets ändern würden («Naben»: Registrierungen, zentrale Konfiguration,
Sammelexporte), kommen in ein kleines **Fundament-Ticket**. Es läuft allein, wird
abgenommen und nach main gebracht. Erst dann zweigen die Bahnen ab.

Für jede Schnittstelle zwischen zwei Bahnen steht in beiden Tickets derselbe Block:

```
SCHNITTSTELLE <Name>: Eigentümer <Ticket>. Signatur, Einheiten, Rundung, Fehlerfall,
  Leerfall: … Nur der Eigentümer ändert sie; alle anderen melden NEEDS_CONTEXT.
```

Rundung, Einheiten, Reihenfolge und Leerfall ausdrücklich hinschreiben. Was zwischen
zwei Tickets liegt und niemandem gehört, bleibt sonst falsch.

## 3 Grösse

Richtig ist ein Ticket, das ein Worker in einem Lauf schafft und ein Prüfer in einem
Lauf **vollständig** nachrechnen kann. Die Zahlen sind Startwerte; miss im Projekt nach
und trag bessere in `docs/fabrik.md` ein.

| | zu klein | passend | zu gross |
|---|---|---|---|
| Ergebnis | allein nicht prüfbar | ein Verhalten, ein Satz ohne «und ausserdem» | mehrere unabhängige Verhalten |
| Akzeptanzkriterien | keines eigenes | 2 bis 6 | über 8 |
| Erwarteter Diff ohne Erzeugtes | unter ~30 Zeilen | ~50 bis 400 Zeilen | über ~600 Zeilen |
| Geänderte Dateien | – | 1 bis 8 | über 12 |
| Zu lesender Kontext | länger als der Diff wert ist | bis etwa 15 Dateien | «das ganze Modul» |
| Offene fachliche Fragen | – | 0 | 1 oder mehr |

- **Zu klein** → mit dem Nachbarn zusammenlegen, der denselben Kontext liest. Jedes
  Ticket bezahlt Einlesen, Gate und Abnahme; mehrere Kleinigkeiten sind EIN
  Sammelticket.
- **Zu gross** → entlang einer Stelle teilen, an der das Zwischenergebnis für sich grün
  und prüfbar ist: Kern mit Tests, dann Anschluss, dann Folgearbeiten.
- **Mechanische Massenänderung** (Umbenennung über viele Dateien) darf gross sein, wenn
  ein Kommando sie vollständig prüft. Sie läuft allein.
- Zwei Spalten «zu gross» oder ein `DONE_TEILWEISE` heisst: neu schneiden, nicht
  nochmals starten.

## 4 Berührung: fünf Ebenen

Tickets dürfen gleichzeitig laufen, wenn sie sich in keiner Ebene überschneiden.

| Ebene | Frage | Wie feststellen |
|---|---|---|
| 1 Quelltext | Gleiche Dateien? Liest eines, was ein anderes ändert? | `scripts/beruehrung.sh <tickets>` |
| 2 Abgeleitete Erwartungen | Ändern beide ein Ergebnis oder einen Ausgabetext, den Tests festhalten (Aufzeichnungen, Fingerabdrücke, feste Zahlen)? **Häufigste Falle.** | Aufklärer: «Welche Tests tragen feste Werte, die von X abhängen?» |
| 3 Gemeinsame Zustände | Ändert eines etwas ausserhalb der Versionierung, das andere lesen (Stammdaten, Datenbank, Ports)? | Projektwerte |
| 4 Fortlaufende Listen | Fügen beide an Logs oder nummerierte Reihen an? | Nummern im Ticket fest reservieren, nur am Ende anfügen; dann parallel erlaubt |
| 5 Fachliche Abhängigkeit | Braucht eines Ergebnis, Entscheid oder Schnittstelle des anderen? | Plan |

Faustregeln:

- Gleiche Datei heisst gleiche Bahn. Ausnahme nur bei klar getrennten Abschnitten und
  einem Grund im Plan.
- Meldet das Skript `LIEST`: das lesende Ticket kommt danach. Gleichzeitig nur, wenn sich das
  Gelesene nachweislich nicht ändert oder als SCHNITTSTELLE vorher festgeschrieben ist.
- Zwei Tickets, die Ergebnisse oder Ausgabetexte desselben Kerns ändern, sind seriell,
  auch wenn sie verschiedene Funktionen anfassen.
- Ein neues, optionales Feld, ohne das alles bitgleich bleibt, verträgt sich mit fast
  allem. Lass die Bitgleichheit belegen.
- Kern und Oberfläche vertragen sich, solange die Oberfläche nur liest. Hat sie Tests
  mit festen Totalen: vor ihrer Abnahme main in ihren Zweig holen.
- Reine Doku, Recherchen und Entwürfe laufen nebenher.
- Ein Ticket an einem gemeinsamen Zustand startet, wenn kein Worktree offen ist.

Im Zweifel seriell. Eine serielle Übergabe kostet Zeit, ein verpasster Konflikt kostet
einen Worker, eine Abnahme und möglicherweise einen Fehler in main.

## 5 Lohnt sich parallel, und wie breit?

Schätze je Ticket die Arbeit grob in Punkten (S = 1, M = 2, L = 4). Rechne:

    Nutzen = Summe aller Punkte / (längste Bahn + 1 je zusätzlicher Bahn für Abgleich und Merge)

- **Unter etwa 1.5**: seriell in einem Worktree. Schneller wird es kaum, teurer sicher.
- **Ab etwa 1.5**: parallel. Beispiel: drei Bahnen mit 4, 4 und 3 Punkten:
  11 / (4 + 2) = 1.8, parallel. Zwei Bahnen mit 4 und 1: 5 / (4 + 1) = 1, seriell.

Breite: die **kleinste** dieser Zahlen.

1. Bahnen, die sich wirklich nicht berühren.
2. Was der Rechner trägt: `lauf.py frei`, gemessen statt geschätzt. `wt-neu.sh` prüft es vor
   jeder weiteren Bahn.
3. Was du abnehmen und mergen kannst. Gab es in der letzten Runde einen Merge-Konflikt oder
   wartende Abnahmen: eine Bahn weniger.
4. Was der Mensch an Entscheiden und Meilensteinen noch wirklich liest.

Lange Bahnen zuerst starten; Kurzes füllt Lücken. Kundschafter und Aufklärer zählen
nicht mit, sie schreiben nicht.

## 6 Bahnen-Tabelle für den Plan

```
Fundament (allein, zuerst):   T0 (S)
Bahn A (Kern):                T1 (M) → T4 (M) → T5 (S)   Spielraum eng, Bahnführer
Bahn B (Oberfläche):          T2 (M) → T6 (M)            Spielraum normal
Bahn C (Export):              T3 (M) → T7 (M)            Spielraum normal
Allein im Hauptbaum:          T8 (Stammdaten) – wenn alle Worktrees zu sind
Wartet auf Entscheid:         T9 (E12 Mindestpreis)
Nutzen: (5 + 4 + 4) / (5 + 2) = 1.9 → parallel
```

Schreib die Rechnung wirklich hin. Kommt «lohnt nicht» heraus, gilt das.
