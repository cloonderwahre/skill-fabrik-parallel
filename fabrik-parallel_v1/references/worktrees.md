# Worktrees: Berührungsanalyse, Kommandos, Fallen

## Inhalt
1. Projektwerte (was in `docs/fabrik.md` stehen muss)
2. Berührungsanalyse im Detail
3. Kommandos: anlegen, abnehmen, zusammenführen, aufräumen
4. Abgleich als Arbeitsblatt
5. Typische Fallen

## 1 Projektwerte

Der Skill ist projektneutral. Was je Projekt anders ist, steht in `docs/fabrik.md`:

- **Gate**: Kommando für das schnelle und das volle Gate, wo die Ergebniszeile landet
  (z. B. `.fabrik/gate-status`), wie lange es dauert, wie viele gleichzeitig laufen
  dürfen.
- **Worktree-Ort**: z. B. `~/<projekt>-wt/<ID>`.
- **Verknüpfen** (`.fabrik/worktree-links`, ein Pfad je Zeile): nicht versionierte
  Ordner, die der Code nur liest oder die gross sind (Abhängigkeiten, Quelldaten,
  Arbeitsordner).
- **Kopieren** (`.fabrik/worktree-copies`): nicht versionierte Ordner, in die Läufe
  schreiben (erzeugte Ausgaben). Jeder Worktree bekommt seine eigene Kopie.
- **Gemeinsame Zustände**: Dateien, die alle Worktrees über einen festen Pfad lesen
  (Stammdaten, Datenbank). Wer sie ändert, arbeitet im Hauptbaum und allein.
- **Nach einem Merge neu erzeugen**: Kommandos für alles, was aus dem Code gebaut wird
  und in main aktuell sein muss.
- **Tabu-Domänen** und wer sie freigibt.
- **Secrets-Scan** vor dem Commit.
- **Kontextgrenze** und wie sie gemessen wird.
- **Scratch-Ort** für Worker und Prüfer.

Fehlt etwas davon, gilt die sichere Annahme: ein volles Gate gleichzeitig, erzeugte
Ausgaben kopieren statt verknüpfen, Scratch in einem nicht versionierten Projektordner.

## 2 Berührungsanalyse im Detail

Für jedes Ticket hältst du fünf Angaben fest. Zwei Tickets dürfen gleichzeitig laufen,
wenn sie sich in keiner der fünf überschneiden.

| Ebene | Frage | Wie feststellen |
|---|---|---|
| Quelltext | Welche Dateien und Funktionen ändert es? | Write-Set; Kundschafter für Aufrufer |
| Abgeleitete Erwartungen | Ändert es ein Ergebnis oder einen Text der Ausgabe, den Tests festhalten (Aufzeichnungen, Fingerabdrücke, feste Zahlen)? | Aufklärer: «Welche Tests tragen feste Werte, die von X abhängen?» |
| Gemeinsame Zustände | Ändert es etwas ausserhalb der Versionierung, das andere lesen? | Projektwerte |
| Fortlaufende Listen | Fügt es an Logs oder nummerierten Reihen an? | im Ticket Nummern reservieren |
| Fachliche Abhängigkeit | Braucht es ein Ergebnis oder einen Entscheid aus einem anderen Ticket? | Plan |

Faustregeln aus der Praxis:

- **Zwei Tickets, die Preise, Ergebnisse oder Ausgabetexte desselben Kerns ändern,
  sind seriell** – selbst wenn sie verschiedene Funktionen anfassen. Beide führen
  dieselben Aufzeichnungen nach; einzeilige JSON-Aufzeichnungen ergeben Konflikte, die
  nur ein Worker lösen kann.
- **Ein Ticket, das ein neues, optionales Feld einführt und ohne dieses Feld alles
  bitgleich lässt, verträgt sich** mit fast allem. Lass den Worker die Bitgleichheit
  belegen.
- **Kern und Oberfläche vertragen sich**, solange die Oberfläche nur liest. Aber: Hat
  die Oberfläche Tests mit festen Totalen, kann ein Kern-Ticket sie kippen. Dann vor
  der Abnahme der Oberfläche main in ihren Zweig mergen und ihre Tests laufen lassen.
- **Reine Doku, Recherchen, Entwürfe ausserhalb des Repos** laufen immer nebenher.
- **Ein Ticket, das einen gemeinsamen Zustand ändert**, startet, wenn kein Worktree
  offen ist. Plane dieses Fenster bewusst: lass die laufenden Bahnen auslaufen, starte
  nichts Neues, dann das eine Ticket allein.

Trag das Ergebnis als Bahnen-Tabelle in den Plan ein:

```
Bahn A (Kern, seriell):      T1 → T4 → T5
Bahn B (Oberfläche, seriell): T2 → T6
Bahn C (Doku):                T3
Allein im Hauptbaum:          T7 (Stammdaten) – wenn A und B leer sind
Wartet auf Entscheid:         T8 (Frage 2)
```

## 3 Kommandos

Anlegen (oder `scripts/wt-neu.sh <ID>` aus dem Hauptbaum):

```bash
git -C <haupt> status --porcelain --untracked-files=all   # muss leer sein
git -C <haupt> worktree add -b <zweig> <wt-ort>/<ID> main
# je Zeile in .fabrik/worktree-links:  ln -s <haupt>/<pfad> <wt>/<pfad>
# je Zeile in .fabrik/worktree-copies: cp -r <haupt>/<pfad> <wt>/<pfad>
# Ticket nach <wt>/.fabrik/tickets/<ID>.md, Write-Set nach <wt>/.fabrik/writeset
```

Nach dem Lauf des Workers, im Worktree:

```bash
git status --porcelain --untracked-files=all   # gegen das Write-Set halten
git rev-parse --short HEAD                     # = Basis?
cat .fabrik/gate-status
```

Nach der Abnahme:

```bash
git add -A <projektpfade> .fabrik/tickets/<ID>.md
git diff --cached | grep -nEi '<muster des secrets-scans>'   # muss leer sein
git commit -m "<ID>: <was>"
```

Zusammenführen, im Hauptbaum:

```bash
git status --porcelain            # leer
git merge --no-ff <zweig> -m "Merge <ID> (<was>)"
# bei Konflikt: git diff --name-only --diff-filter=U
#   Listen/Logs  → beide Einträge behalten, Marken entfernen, git add
#   alles andere → Ticket <ID>-merge an einen Worker, danach Abnahme des Stands
<volles gate>                     # nur wenn kein anderes läuft
<ausgaben neu erzeugen>
git worktree remove --force <wt-ort>/<ID> && git branch -d <zweig>
```

main in einen Zweig holen, bevor abgenommen wird (wenn main Relevantes bekommen hat):

```bash
git -C <wt> add -A … && git -C <wt> commit -m "<ID>: Werk"   # Werk sichern
git -C <wt> merge --no-ff main
# Konflikt im Code → derselbe oder ein frischer Worker löst ihn (kein git für ihn)
# danach: betroffene Tests im Worktree, dann Prüfer auf dem zusammengeführten Stand
```

Warten auf ein freies Gate, ohne zu blockieren: als Hintergrundkommando eine Schleife,
die prüft, ob noch ein Testlauf läuft, und danach Gate und Neubau startet. In der
Zwischenzeit arbeitest du an anderen Bahnen – aber du merged nichts Weiteres in den
Baum, den das Gate gerade prüft.

## 4 Abgleich als Arbeitsblatt

Bei jedem Anlass (Antwort des Menschen, Merge, übergreifender Befund, jedes dritte
Ticket) gehst du die offenen Worktrees durch:

```
Anlass: <Entscheid / Merge von X / Befund>
Worktree <ID-1>: betrifft?  nein | Nachtrag | main holen | Folgeticket | Bahn ändern
Worktree <ID-2>: …
Wartende Tickets: wird eines frei? wird eines hinfällig?
Neue Tickets: …
```

Ein Nachtrag im Ticket sieht so aus:

```
NACHTRAG <Datum> – <Anlass>
 Frage: … (Möglichkeiten a / b / c)   Antwort (wörtlich): «…»
 Vorgabe N: … (ersetzt/ergänzt Vorgabe M)
 Sonst nichts umbauen. Danach <Tests>, Gate. Bericht ≤ 10 Zeilen.
```

Der Prüfer bekommt den Ticket-Text immer samt Nachträgen.

## 5 Typische Fallen

- **Der Bau in main ist alt.** Worker bauen in ihren Kopien; main wird nur neu gebaut,
  wenn du es tust. Der Mensch öffnet die Datei in main.
- **Automatisch zusammengeführt heisst nicht richtig.** Eine neue Prüfung aus Ticket A
  und neue Zeilen aus Ticket B können sich widersprechen, ohne dass git etwas meldet.
  Lass nach jeder Zusammenführung zweier Tickets derselben Ebene die Tests beider
  laufen.
- **Der Prüfer vergleicht gegen den falschen Stand.** Sag ihm den Basis-Commit; main
  ist inzwischen weiter.
- **Zwei Gates gleichzeitig** verfälschen Laufzeittests und füllen den Speicher. Worker
  und Prüfer prüfen vor dem Start, ob eines läuft, und warten.
- **Scratch im Worktree** verschwindet mit dem Worktree. Was bleiben soll
  (Wirkungsnachweise, Verdikte), gehört in den gemeinsamen Arbeitsordner.
- **Verknüpfte Arbeitsordner**: Skripte dort laden den Code über einen relativen Pfad
  aus dem Hauptbaum statt aus dem Worktree. Sag den Workern, den Worktree mit absolutem
  Pfad zu laden.
- **Halbfertig liegen gelassene gemeinsame Zustände.** Ein Ticket, das eine nicht
  versionierte Datei ändert und die Folgearbeit nicht schafft, stellt die Sicherung
  zurück und meldet das.
- **Parallele Fragen an den Menschen** mit gleicher Nummerierung. Gib jeder Frage einen
  eindeutigen Namen; ist eine Antwort mehrdeutig zuordenbar, frag kurz nach, bevor ein
  Ticket auf der falschen Lesart startet.
