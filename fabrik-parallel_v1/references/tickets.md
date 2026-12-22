# Tickets: Format und Statuskontrakt

Ein Ticket ist alles, was der Worker weiss. Er kennt weder den Verlauf noch die
anderen Tickets. Schreib es so, dass jemand Kluges ohne Vorwissen es ausführen kann –
und erkennt, wann er anhalten muss.

## Format

```
Ticket <ID> – <Titel>
ROLLE: Umsetzer | Spezialist (mit Grund; bei Tabu-Domäne: wodurch freigegeben)
ARBEITSORT: Worktree <pfad> (Zweig <name>, Basis <commit>), NICHT der Hauptbaum und
  kein anderer Worktree. Was nicht angefasst wird (gemeinsame Zustände, andere
  Bereiche). Scratch nur nach <ort>.
PARALLEL LÄUFT: <andere Tickets in einem Satz> – deshalb: reservierte Nummern
  (ADR …, Entscheid …), Listen nur am Ende anfügen, <Bereich> nicht anfassen.
Frage und Entscheid: Möglichkeiten a / b / c, Antwort des Menschen WÖRTLICH (mit
  Verweis auf die Antwortdatei).
Ziel: ein Satz.
Kontext lesen: Pfade mit ungefähren Zeilen. Keine eingefügten Inhalte.
Vorgaben: nummeriert. Je Vorgabe ein Zahlenbeispiel, wo es um eine Regel geht.
  Dazu immer:
  - was unverändert bleiben muss und wie das zu belegen ist,
  - wann NEEDS_CONTEXT statt eigener Entscheidung gilt,
  - welche bestehenden Erwartungen ausdrücklich freigegeben sind,
  - «Reicht der Kontext nicht: DONE_TEILWEISE mit genauer Liste des Fehlenden.»
Write-Set: ein Pfad je Zeile.
Akzeptanzkriterien: nummeriert, je einzeln prüfbar (Kommando oder Zahl); Zahl der
  verlangten Negativproben; das Gate.
Nicht Teil: …
Abgabe: Status, Bericht ≤ 25 Zeilen, kein Commit, kein git add/stash/checkout/reset.
```

## Grösse

Ein Ticket ist richtig geschnitten, wenn ein Worker es in einem Lauf schafft und ein
Prüfer es in einem Lauf abnehmen kann. Füllt ein Ticket erfahrungsgemäss den Kontext
(Regeländerung + Vergleich über viele Fälle + viele nachzuführende Erwartungen +
Doku), teile es: Kern und Test zuerst, Folgearbeiten als zweites Ticket derselben Bahn.

## Was ein gutes Ticket im Parallelbetrieb zusätzlich leistet

- Es nennt den **Basis-Commit**, damit Worker und Prüfer gegen den richtigen Stand
  vergleichen.
- Es **reserviert Nummern** für fortlaufende Listen.
- Es verlangt einen **Nachweis der Wirkung** (was ändert sich, was bleibt bitgleich),
  der in einem gemeinsamen Arbeitsordner liegen bleibt – der Prüfer und spätere
  Tickets brauchen ihn.
- Es sagt, welche **selbst gesetzten Regeln** der Worker auflisten muss (alles, was
  weder Ticket noch Spezifikation vorgibt), damit du sie dem Menschen vorlegen kannst.

## Nachträge

Ändert sich etwas, während der Worker läuft oder nachdem er fertig ist, wird das Ticket
nicht umgeschrieben, sondern um einen datierten Nachtrag ergänzt (Form:
`references/worktrees.md`, Abschnitt 4). So bleibt nachvollziehbar, was wann galt, und
der Prüfer sieht den ganzen Auftrag.

## Statuskontrakt

| Status | Bedeutung | Was du tust |
|---|---|---|
| `DONE` | Alles umgesetzt, Gate grün. | Write-Set prüfen, blinde Abnahme. |
| `DONE_TEILWEISE` | Ein benannter Teil fehlt (meist Kontext voll). | Frischer Worker mit Nachtrag «Abschluss»: was fertig ist und bleibt, was fehlt. |
| `NEEDS_CONTEXT` | Eine Vorgabe widerspricht Code, Test oder Spezifikation, oder eine Regel fehlt. | Beantworten, wenn es dein Entscheid ist (freigegebene Erwartung, Write-Set um eine belegte Zeile); sonst dem Menschen vorlegen. Antwort als Nachtrag, denselben Worker fortsetzen. |
| `BLOCKED` | Es geht technisch nicht weiter. | Ursache klären; Eskalation. |

Gate rot oder Ausgabe abgeschnitten gilt als `BLOCKED`, egal was der Worker schreibt.

## Verdikte des Prüfers

`BESTÄTIGT` · `BESTÄTIGT_MIT_BEFUNDEN` · `FRAGLICH` · `ZURÜCKGEWIESEN` – je mit dem,
was er mit welchen Zahlen geprüft hat, den Befunden mit Schwere und `pfad:zeile`, und
der Liste der Regeln, die das Werk selbst gesetzt hat. Höchstens rund 25 Zeilen, in
eine Datei geschrieben.
