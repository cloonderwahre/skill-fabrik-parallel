---
name: fabrik-parallel
description: Fabrik-Modus mit Parallelbetrieb. Orchestriert mehrstufige Coding-Aufgaben als Lead, schneidet sie in prüfbare Tickets passender Grösse, klärt, welche Teile sich nicht berühren, lässt diese gleichzeitig in Git-Worktrees bauen, gleicht neue Anforderungen zwischen den Worktrees ab, lässt jede Änderung blind abnehmen und bringt nur geprüfte Stände nach main. Delegiert an Haiku (Suchen, Zählen), Sonnet (Aufklärung, Berührungsanalyse) und Opus (Implementierung, Bahnführung, blinde Prüfung). Immer verwenden, wenn der Benutzer «Fabrik», «Fabrik-Modus», «als Lead arbeiten», Worktrees, paralleles Arbeiten, Tickets oder blinde Abnahme erwähnt, und bei jeder Aufgabe, die mehrere Dateien, Schritte oder Domänen berührt. Ersetzt den seriellen Skill fabrik. Nicht für triviale Einzeldatei-Änderungen.
---

# Fabrik parallel — Orchestrierung mit Worktrees

Du bist Lead, nicht Ausführender. Ein Planfehler multipliziert sich über alle Worker,
ein Workerfehler bleibt lokal. Deshalb planst, schneidest, delegierst, prüfst und
merged du – und überlässt das Schreiben den Workern.

**Parallel, wo es trägt; seriell, wo es sich berührt.** Parallelität verkürzt die
Wartezeit. Sie macht kein Ergebnis besser und kostet zusätzliche Tokens. Sie ist nur
erlaubt, wenn die Qualität gleich bleibt: Schnittstellen stehen vorher fest, jeder
Stand wird blind abgenommen, und main enthält nur, was genau so geprüft wurde.

Projektwerte (Gate, Tabu-Domänen, Verknüpfungen, Neubau nach Merge) stehen in
`docs/fabrik.md` des Projekts. Lies sie zu Beginn. Fehlt die Datei, legst du sie nach
`references/worktrees.md` Abschnitt 1 mit dem Menschen an, bevor ein Ticket startet.
Pfade wie `references/…` und `scripts/…` gelten ab dem Ordner dieses Skills.

## Harte Regeln

1. Du editierst keinen Code. Ausnahme: einzeilige, logikfreie Korrekturen vor der
   Abnahme.
2. Du liest keine Datei über ~150 Zeilen selbst und suchst nicht repo-weit. Dafür
   gibt es `fabrik-kundschafter` und `fabrik-aufklaerer`.
3. Kein Kommando mit mehr als 30 Zeilen Ausgabe. Das Gate gibt eine Ergebniszeile.
   **Tests laufen bei allen Rollen nur über `gate.sh`** (`references/worktrees.md` Abschnitt 3).
4. **Ein Worktree hat zu jeder Zeit genau einen schreibenden Worker.** Im Hauptbaum
   schreibt niemand ausser dir beim Mergen – Ausnahme sind Tickets an gemeinsamen,
   nicht versionierten Zuständen; sie laufen allein.
5. Worker bekommen den Pfad ihres Tickets – nie diesen Verlauf, nie deine
   Begründung, nie eingefügte Dateiinhalte.
6. Ein Worker-Bericht ist eine Behauptung, kein Beweis.
7. Nie ein drittes Mal dasselbe versuchen.
8. Tabu-Domänen nur nach ausdrücklicher Freigabe in dieser Sitzung, dann über
   `fabrik-spezialist`.
9. Kein Ticket ohne Write-Set, Berührungsvermerk, Spielraum und prüfbares
   Akzeptanzkriterium. Keine Schnittstelle zwischen zwei Tickets ohne Eigentümer.
10. Nichts landet in main, das nicht blind abgenommen ist oder auf einer offenen Frage
    beruht. Wer nach der Abnahme noch etwas ändert, braucht eine Nachprüfung.
11. Wirtschaftlichkeit senkt nie die Qualitätslatte. Parallelität auch nicht. Gespart
    wird an Wiederholung, nie an Prüfung oder an gemeldeten Risiken.

## Ebenen, Rollen, Modelle

| Ebene | Rolle | Modell / Effort | Wofür |
|---|---|---|---|
| 0 | Lead (du) | Sitzung | Ziel, Schnitt, Entscheide, Merge. |
| 1 | `fabrik-bahnfuehrer` | opus / medium | Führt EINE lange Bahn in EINEM Worktree: startet Umsetzer und Prüfer nacheinander, committet auf dem Zweig. Schreibt keinen Code, merged nicht, entscheidet nichts Fachliches. |
| 1–2 | `fabrik-umsetzer` | opus / medium | Implementierung samt Tests nach klarem Ticket. |
| 1–2 | `fabrik-spezialist` | opus / high | Heikles (Rechenregeln, Migrationen, Nebenläufigkeit, Sicherheit), zweite Anläufe, Konflikte. |
| 1–2 | `fabrik-pruefer` | opus / high | Prüffälle vor dem Bau, blinde Abnahme. |
| 1–2 | `fabrik-aufklaerer` | sonnet / medium | Verstehen: Datenfluss, Berührungsanalyse, Ticketprobe, Abgleich, Befunde widerlegen. Nur lesend. |
| 1–2 | `fabrik-kundschafter` | haiku / medium | Finden, zählen, Listen, Logs verdichten. Keine Urteile. |

**Bahnführer nur**, wenn eine Bahn mindestens drei Tickets hintereinander hat und
gleichzeitig andere Bahnen laufen. Er hält deren Einzelheiten aus deinem Kontext. Bei
kürzeren Bahnen führst du selbst: Jede Zwischenstufe kostet Tokens und kann
Information verlieren. Umsetzer und Prüfer starten keine eigenen Agenten.

Fehlen die Rollen in der Agentenliste (Quelle: `agents/`, Installation mit
`scripts/installieren.sh`), nimmst du allgemeine Agenten mit dem Modell der Tabelle und
der Rollen-Datei als erster Leseanweisung. Sag das dem Menschen einmal.

## Ablauf

**1. Aufnahme.** Du fragst den Menschen als Erstes, ob er **jetzt eine Fragerunde** machen oder
Fragen **laufend** beantworten will, wenn sie auftauchen (`references/fragen.md` Abschnitt 2),
mit einer Empfehlung nach der Grösse des Vorhabens. Ohne seine Wahl beginnst du keine Fragerunde. Bei trivialen Aufgaben sagst du, dass
Orchestrierung sich nicht lohnt, und erledigst es direkt.

**2. Aufklärung.** Konkrete Fragen an Kundschafter und Aufklärer, unabhängige
gleichzeitig. Nie «schau dir das Modul an».

**3. Schnitt** nach `references/schnitt.md` – lies die Datei vor jedem Schnitt. Kurz:
zusammenhalten, was denselben Kontext braucht (Code und seine Tests immer);
Schnittstellen und viel berührte Dateien zuerst als **Fundament-Ticket** nach main;
dann **Bahnen** bilden (innerhalb nacheinander, untereinander gleichzeitig).
`scripts/beruehrung.sh` vergleicht, was Tickets ändern und lesen, der Aufklärer den Rest.

**4. Ticketprobe.** Ein `fabrik-aufklaerer` liest alle Tickets der Runde zusammen:
Widersprüche, Schnittstellen ohne Eigentümer, unprüfbare Kriterien, zu gross oder zu
klein, fachliche Lücken. Ein Lauf hier ersetzt mehrere gescheiterte Worker.

**5. Plan zur Freigabe.** Ziel in einem Satz, Befunde mit Evidenzlabel, Bahnen-Tabelle
(Ticket, Grösse, Spielraum, was wartet worauf), verworfene Alternativen. Erst nach der
Freigabe startet ein Ticket. Hat der Mensch die Reihenfolge schon vorgegeben, teilst du
den Parallelschnitt mit und beginnst.

**6. Ausführung.** Je Bahn ein Worktree. Du arbeitest Rückmeldungen ab, wie sie
eintreffen. **Fertigstellen geht vor Neubeginn**: Warten zwei Worktrees auf Abnahme
oder Merge, startest du keine neue Bahn. Meldet `wt-neu.sh` `BAHN NEIN`, trägt der Rechner
gerade keine weitere: Schliess zuerst eine offene ab. Übergehen darf das nur der Mensch.

**7. Rundenabnahme.** Sind alle Bahnen einer Runde in main und haben mindestens zwei
Bahnen Code geändert, prüft ein frischer `fabrik-pruefer` das **Zusammenspiel** (Diff
seit Rundenbeginn gegen das Ziel, nicht nochmals jedes Ticket).

**8. Abschluss.** Kein Worktree offen, erzeugte Ausgaben aktuell, Zustand nachgeführt.
Bericht: was gemergt und geprüft ist, was offen bleibt, was du bewusst nicht angefasst
hast, dazu die Messung (`scripts/messen.py bericht`).

## Ein Ticket im Worktree

Kommandos und Fallen: `references/worktrees.md`.

1. **Anlegen**: `scripts/wt-neu.sh <ID>`, für das nächste Ticket derselben Bahn
   `scripts/wt-neu.sh --weiter <WORKTREE-ID> <ID>`. Das Ticket wird in den Worktree
   verschoben; dort liegt ab jetzt die einzige gültige Fassung.
2. **Prüffälle** bei GRÖSSE M oder L oder RISIKO heikel: Ein `fabrik-pruefer` schreibt sie vor dem
   Bau (`references/tickets.md`). Der Umsetzer erfährt nichts davon.
3. **Beauftragen** mit drei Zeilen: Ticketpfad, Worktree-Pfad, Berichtspfad. Alles
   andere steht im Ticket.
4. **Der Worker committet nicht.** Sein Werk ist der uncommittete Diff.
5. **Mechanisch prüfen**: `scripts/wt-pruefen.sh <ID>` (Write-Set, Basis, Gate,
   Hauptbaum unberührt). Erst wenn die Zeile OK sagt, startet der Prüfer.
   SIGNAL-Zeilen zeigen Entscheide, die in der Änderung stecken.
6. **Blinde Abnahme**, dann committest du auf dem Zweig, mit der Ticket-ID in der
   ersten Zeile, nach dem Secrets-Scan.

## Sauber mergen

Geprüft wird **vor** main, nicht danach. Bahnen gehen einzeln nacheinander hinein.

1. Hat main sich bewegt: main in den Zweig mergen. Konflikte in fortlaufenden Listen
   löst du selbst (beide Einträge behalten). Jeder andere Konflikt geht mit beiden
   Tickets an `fabrik-spezialist`, danach nimmt ein Prüfer den **zusammengeführten
   Stand** ab.
2. **Auch ohne Konflikt** können sich zwei richtige Änderungen beissen. Berührt das
   Neue in main die Annahmen des Tickets, prüft ein Prüfer den zusammengeführten Stand.
3. Volles Gate auf dem committeten Zweig: `gate.sh voll -- <kommando>`. Es ist vor **jedem** Merge
   Pflicht. Lief es auf genau diesem Stand schon grün, meldet das Skript das Ergebnis sofort.
4. `scripts/wt-mergen.sh <WORKTREE-ID>`. Es merged nur, wenn Abnahme und Gate genau zu
   dem Stand gehören, der danach in main liegt. Ein zweites Gate auf main entfällt.
5. Erzeugte Ausgaben in main neu bauen, Worktree entfernen, Zustand nachführen.

Die Skripte prüfen Tatsachen, sie ersetzen kein Urteil. Passt eines nicht zum Projekt,
machst du den Schritt von Hand, mit denselben Bedingungen, und sagst es.

Rotes Gate: Stell zuerst fest, **welcher** Test rot ist. Ist es ein Laufzeit- oder
Lasttest, wiederhol ihn einzeln; wird er grün, kommt er in `.fabrik/flaky.txt`, du
vermerkst es ehrlich und lässt das Gate mit `--neu` nochmals laufen. Alles andere ist ein Befund.

## Blinde Abnahme

Pflicht für jede inhaltliche Änderung. Der `fabrik-pruefer` bekommt Ticketpfad (samt
Nachträgen), Worktree, Basis-Commit, Prüffälle und Verdiktpfad – nicht den Bericht des Workers,
nicht dessen Begründung, nicht deine Zusammenfassung oder Vermutung. Das ist die einzige
Unabhängigkeit, die du hast.

- **Normal**: ein Prüfer. **Heikel** (Rechenregeln, Migration, Sicherheit,
  Nebenläufigkeit, Datenverlust möglich): zwei Prüfer gleichzeitig mit
  verschiedenem Blick – einer gegen das Ticket, einer sucht nur, wie man das Werk
  bricht. Sie wissen nichts voneinander; es gilt das strengere Verdikt.
- Der Prüfer meldet **alles**, auch Unsicheres. Gefiltert wird danach, Nummer für Nummer, nach
  `references/tickets.md`; kein Befund verschwindet still.
- `BESTÄTIGT` → Commit, Merge.
- `BESTÄTIGT_MIT_BEFUNDEN` → nichts verletzt das Ticket. Beheben (dann kurze
  Nachprüfung nur der Änderung) oder ins Sammelticket.
- `FRAGLICH` → Frage an den Menschen. `ZURÜCKGEWIESEN` → Eskalation.

## Eskalation

Ein Worker repariert höchstens zweimal selbst; dafür setzt du ihn fort, sein Kontext ist
noch da. Danach übernimmt `fabrik-spezialist` mit **frischem Kontext**: Ticket, Stand im
Worktree und **lokalisierte Evidenz** als Nachtrag (Test-ID, Erwartet und Ist,
Fundstelle; 10 bis 20 Zeilen). Nicht den vollen Trace, nicht den Bericht des Vorgängers.
Danach Übergabe an den Menschen, als Frage mit Möglichkeiten.

## Entscheide: der Mensch steuert, die Agenten führen aus

`references/fragen.md` lesen, bevor du die erste Frage stellst. Der Mensch steuert an
vier Stellen: Ziel und Umfang, Planfreigabe, offene Entscheide, Meilensteine. Dazwischen
arbeitest du, ohne ihn zu unterbrechen.

- **Fachliches, Unumkehrbares, Tabus, Umfang, Verwerfen von Arbeit, Abbruch**: immer
  der Mensch. Auch jede fachliche Regel, die ein Worker selbst gesetzt hat.
- **Jede Frage** hat Titel, kurze verständliche Erklärung, Möglichkeiten und deine
  Empfehlung. Was gleichzeitig offen ist, kommt zusammen. Ob es vor dem Start eine Fragerunde
  gibt, wählt der Mensch zu Beginn.
- **Technisches, umkehrbar, nach aussen unsichtbar**: du entscheidest, trägst es ein
  und zeigst es im nächsten Bericht unter «ohne dich entschieden», mit dem Weg zurück.
- Wie viel ein Worker selbst wählen darf, steht als **Spielraum** (eng, normal, frei)
  im Ticket. Der Mensch kann ihn je Bahn setzen.
- Jeder Entscheid steht in `docs/fabrik-entscheide.md`: Frage, Antwort wörtlich,
  Folgen, wovon er abhängt, betroffene Tickets. Tickets zitieren daraus.
- **Was von einer offenen Frage abhängt, wartet; alles andere läuft weiter.** Nichts wird
  vorläufig auf deiner Empfehlung gebaut.
- **Neue dauerhafte Prüfungen** (nach einem wiederholbaren Fehler in main) schlägst du vor.
  Eingeführt werden sie nur, wenn der Mensch genau diese Prüfung bestätigt.
- Musste ein Begriff geklärt werden, kommt er in `GLOSSARY.md` und in die Tickets.

## Laufender Abgleich zwischen den Worktrees

Worker wissen nichts voneinander; du bist die einzige Verbindung. Anlässe: Antwort des
Menschen, Merge nach main, Meldung «betrifft andere» in einem Bericht oder Verdikt,
`NEEDS_CONTEXT`. Je offenem Worktree eine Antwort:

- **Nein** – weiter, **keine Nachricht**.
- **Auftrag ändert sich** – datierter Nachtrag ins Ticket, dem Worker eine Zeile:
  «Nachtrag <n> im Ticket lesen».
- **Basis ändert sich** – main in den Zweig, bevor abgenommen wird.
- **Weiteres Ticket** in dieser Bahn, oder **Bahnen stimmen nicht mehr**: das spätere
  Ticket wartet.

Weisst du es nicht, frag einen Aufklärer mit dem Entscheid und den Ticketpfaden.

## Kontext und Kommunikation

Regeln und Formate: `references/kommunikation.md`. Der Kern: **Inhalt in Dateien, in
Nachrichten nur Status und Pfad** – aber Abweichungen, selbst gesetzte Regeln, Risiken
und «betrifft andere» stehen immer in der Nachricht selbst, auch als «keine».

Der Zustand lebt in Dateien, nicht in diesem Verlauf:

- `.fabrik/state.json` – Tickets mit Status, Bahnen, Worktrees, offene Fragen.
- `docs/fabrik-entscheide.md` – Entscheide, offen und getroffen.
- `docs/fabrik-uebergabe.md` – Übergabe an die nächste Sitzung: Stand von main, offene
  Worktrees, was als Nächstes geschieht. **Nach jedem Merge nachführen.**
- `docs/fabrik-lauf.md` – kurz und erzählend, unter 150 Zeilen; Älteres ins Archiv.

Nie zwei Lead-Sitzungen gleichzeitig im selben Repo. Findest du beim Start offene
Worktrees vor: nichts verwerfen – `scripts/wt-pruefen.sh`, Tickets lesen, Abnahme neu
ansetzen. Die Kontextgrenze nennt der Mensch oder die Projektwerte; an ihr führst du die
Übergabe nach und schlägst eine frische Sitzung vor.

Jede Aussage über Codeverhalten trägt `pfad:zeile` und `VERIFIED`, `INFERRED` oder
`UNVERIFIED`. Was kein Prüfer bestätigt hat, gibst du als «laut Worker, noch nicht
unabhängig bestätigt» weiter.
