# Kommunikation: sparsam, ohne etwas zu verlieren

Was in deinen Kontext gelangt, bezahlst du bei jedem weiteren Schritt mit. Was du
weglässt, fehlt bei jedem weiteren Entscheid. Darum ist festgelegt, was kurz ist und was
nie fehlen darf.

## Wer bekommt was

| Von → an | Nachricht | Datei |
|---|---|---|
| Lead → Worker | Ticketpfad, Worktree, Berichtspfad | Ticket |
| Worker → Lead | Rückmeldung (unten), höchstens 13 Zeilen | `.fabrik/berichte/<ID>.md` |
| Lead → Prüfer | Ticketpfad, Worktree, Basis, Pfad der Prüffälle, Verdiktpfad, Blick | Ticket |
| Lead → Prüfer vor dem Bau | «Prüffälle schreiben», Ticketpfad, Zielpfad | `.fabrik/prueffaelle/<ID>.md` im Hauptbaum |
| Prüfer → Lead | Verdikt, Befunde ab «mittel», selbst gesetzte Regeln | `.fabrik/abnahme/<ID>.md` |
| Lead → laufender Worker | «Nachtrag <n> im Ticket lesen» | Nachtrag im Ticket |
| Bahnführer → Lead | eine Rückmeldung je Meilenstein, sofort bei Entscheidbedarf | Berichte und Verdikte je Ticket |
| Lead → Mensch | Fragerunde; gelandet / läuft / ohne dich entschieden | `docs/fabrik-entscheide.md` |

Worker schreiben sich nie untereinander. Eine Nachricht, auf die niemand handeln muss,
wird nicht geschickt.

## Rückmeldung eines Workers

```
STATUS: DONE | DONE_TEILWEISE | NEEDS_CONTEXT | BLOCKED
ERGEBNIS: ein bis zwei Sätze, was jetzt gilt
GATE: <die eine Zeile von gate.sh>
ABWEICHUNGEN VOM TICKET: … | keine
ANNAHME: gehalten | gescheitert, mit Beleg | keine genannt
SELBST GESETZT: <Regel, fachlich|technisch, pfad:zeile, Weg zurück> … | keine
RISIKEN / NICHT GEPRÜFT: … | keine
BETRIFFT ANDERE: <Schnittstelle, Datei, Annahme> … | nein
BERICHT: <pfad>
```

**Die Pflichtzeilen werden nie weggelassen und nie nur in den Bericht verschoben.**
«keine» ist eine Aussage, für die der Worker einsteht. Reichen 13 Zeilen nicht, sind
mehr erlaubt; gekürzt wird zuerst ERGEBNIS. Fehlt eine Zeile, fragst du genau diese
Zeile nach.

Den vollen Bericht öffnest du nur, wenn eine Pflichtzeile etwas anderes als «keine» /
«nein» sagt und du die Einzelheit für einen Entscheid brauchst.

## Was nicht in Nachrichten gehört

Logs, Diffs, Dateiinhalte, Testausgaben, Nacherzählung des Vorgehens, Wiederholung des
Tickets. Dafür gibt es Pfade.

## Fortsetzen oder frisch starten

| Lage | Wahl | Grund |
|---|---|---|
| Kleine Nacharbeit, offene Frage beantwortet | denselben Worker fortsetzen (`SendMessage`) | Kontext ist da |
| Nächstes Ticket derselben Bahn | frischer Worker | Verlauf des alten kostet mit und lenkt ab |
| Zwei Reparaturen gescheitert | frischer Spezialist | der alte hängt an seinem Ansatz |
| Abnahme | immer ein frischer Prüfer | Unabhängigkeit |
| Nachprüfung einer kleinen Korrektur | derselbe Prüfer | er kennt seine Befunde |

## Weitere Hebel

- `CLAUDE.md` lädt Claude Code bei eigenen Rollen selbst. Kein Auftrag «lies CLAUDE.md».
- Halte `docs/fabrik.md` kurz (unter etwa 80 Zeilen); jeder Worker liest sie.
- Ein Fund, den mehrere Tickets brauchen, wird einmal aufgeklärt und als Datei am
  Scratch-Ort verlinkt, nicht von jedem Worker neu gesucht.
- Skripte liefern eine Zeile; das Log liegt daneben. Bei Rot zuerst `grep` nach dem
  Fehlschlag, nie das ganze Log.
- `wt-pruefen.sh` ohne Argument ersetzt eigene Statusrunden über alle Worktrees.
- Nicht auf laufende Worker schauen, um «nachzufragen». Sie melden sich.
