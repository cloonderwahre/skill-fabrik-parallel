# Tickets: Format und Statuskontrakt

Ein Ticket ist alles, was der Worker weiss. Er kennt weder den Verlauf noch die
anderen Tickets. Schreib es so, dass jemand Kluges ohne Vorwissen es ausführen kann –
und erkennt, wann er anhalten muss. Grösse und Zuschnitt: `schnitt.md`.

## Format

Die Überschriften am Zeilenanfang wörtlich übernehmen; die Skripte lesen «Write-Set:»
bis zur nächsten Überschrift.

```
Ticket <ID> – <Titel>
ROLLE: Umsetzer | Spezialist (mit Grund; bei Tabu-Domäne: wodurch freigegeben)
RISIKO: normal | heikel (heikel = zwei Prüfer)
SPIELRAUM: eng | normal | frei
ARBEITSORT: Worktree <pfad> (Zweig <name>), NICHT der Hauptbaum und kein anderer
  Worktree. Scratch nur nach <ort>.
PARALLEL LÄUFT: <andere Tickets in einem Satz> – deshalb: reservierte Nummern
  (ADR …, Entscheid …), Listen nur am Ende anfügen, <Bereich> nicht anfassen.
SCHNITTSTELLE <Name>: Eigentümer <Ticket>. Signatur, Einheiten, Rundung, Fehlerfall …
Entscheide: <Nummer aus docs/fabrik-entscheide.md>, Antwort des Menschen WÖRTLICH.
Ziel: ein Satz.
Kontext lesen: Pfade mit ungefähren Zeilen. Keine eingefügten Inhalte.
Vorgaben: nummeriert. Je Vorgabe ein Zahlenbeispiel, wo es um eine Regel geht. Dazu:
  - was unverändert bleiben muss und wie das zu belegen ist,
  - welche bestehenden Erwartungen ausdrücklich freigegeben sind.
Write-Set:
src/genauer/pfad.py
tests/test_pfad.py (neu)
Akzeptanzkriterien: nummeriert, je einzeln prüfbar (Kommando oder Zahl); Zahl der
  verlangten Negativproben; welches Gate.
Nicht Teil: …
```

Im Write-Set steht ein Pfad je Zeile. `ordner/` und `*` sind erlaubt, aber nur, wenn
kein anderes Ticket dort schreibt. Basis-Commit und Regeln wie «kein Commit» stehen
nicht im Ticket: die Basis hält `.fabrik/basis` fest, die Regeln trägt die Rolle.

## Spielraum

| | Worker darf selbst wählen | Worker muss melden und warten (`NEEDS_CONTEXT`) |
|---|---|---|
| **eng** | Namen lokaler Variablen, Testaufbau | alles andere, das das Ticket nicht vorgibt |
| **normal** | innere Struktur, Hilfsfunktionen im Write-Set | Schnittstellen, neue Abhängigkeiten, fachliche Regeln |
| **frei** | auch Aufbau und Technik innerhalb des Write-Sets | fachliche Regeln, Schnittstellen zu anderen Tickets |

Fachliche Regeln, Tabus und der Schreibbereich sind bei **keiner** Stufe frei. Was der
Worker gewählt hat und jemand anderes anders gewählt hätte, meldet er unter «SELBST
GESETZT».

## Wirkung nachweisen

Ändert ein Ticket Ergebnisse, verlangt es einen Nachweis (was ändert sich um wie viel,
was bleibt bitgleich), der als Datei am Scratch-Ort liegen bleibt.

## Nachträge

Ändert sich etwas, wird das Ticket nicht umgeschrieben, sondern ergänzt. Der Prüfer
sieht so den ganzen Auftrag.

```
NACHTRAG <n> (<Datum>) – <Anlass>
 Entscheid <Nummer>: Antwort (wörtlich): «…»
 Vorgabe N: … (ersetzt/ergänzt Vorgabe M)
 Write-Set zusätzlich: … (dieselbe Zeile auch in .fabrik/writeset eintragen)
```

## Statuskontrakt

| Status | Bedeutung | Was du tust |
|---|---|---|
| `DONE` | Alles umgesetzt, verlangtes Gate grün. | `wt-pruefen.sh`, blinde Abnahme. |
| `DONE_TEILWEISE` | Ein benannter Teil fehlt (meist Kontext voll). | Frischer Worker mit Nachtrag «Abschluss»: was fertig ist und bleibt, was fehlt. Schnitt prüfen. |
| `NEEDS_CONTEXT` | Eine Vorgabe widerspricht Code, Test oder Spezifikation, oder eine Regel fehlt. | Technisch: selbst beantworten. Fachlich: dem Menschen vorlegen. Antwort als Nachtrag, denselben Worker fortsetzen. |
| `BLOCKED` | Es geht technisch nicht weiter. | Ursache klären; Eskalation. |

Gate rot oder Rückmeldung abgeschnitten gilt als `BLOCKED`, egal was der Worker schreibt.

## Verdikte des Prüfers

`BESTÄTIGT` · `BESTÄTIGT_MIT_BEFUNDEN` · `FRAGLICH` · `ZURÜCKGEWIESEN`, in
`.fabrik/abnahme/<ID>.md`. Bei heiklen Tickets schreibt der zweite Prüfer nach
`<ID>-bruch.md`; ist sein Verdikt strenger, überträgst du es in `<ID>.md`. Ein Verdikt
gilt nur für den Werkstand, der darin steht.
