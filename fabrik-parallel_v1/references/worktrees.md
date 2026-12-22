# Worktrees: Projektwerte, Kommandos, Abgleich, Fallen

Schnitt und Berührungsanalyse stehen in `schnitt.md`.

## 1 Projektwerte

Der Skill ist projektneutral. Was je Projekt anders ist, steht in `docs/fabrik.md`,
unter etwa 80 Zeilen, weil jeder Worker die Datei liest:

- **Gate**: Kommando für das schnelle und das volle Gate, Dauer. Volle Gates laufen
  einzeln; `gate.sh` stellt sie in eine Warteschlange.
- **Einrichten**: Kommando, das in einem frischen Worktree die Abhängigkeiten bereitstellt.
- **Worktree-Ort**, falls nicht `../<projekt>-wt/<ID>`.
- **Verknüpfen** (`.fabrik/worktree-links`, ein Pfad je Zeile): nicht versionierte
  Ordner, die der Code nur **liest** (Quelldaten, Arbeitsordner).
- **Kopieren** (`.fabrik/worktree-copies`): nicht versionierte Ordner, in die Läufe
  **schreiben** (erzeugte Ausgaben, kleine Konfiguration wie `.env`).
- **Laufzeit je Worktree**: Ports, Datenbankname, Temp-Ordner aus der Platznummer in
  `.fabrik/platz` ableiten (z. B. Port 3000 + Platz × 10).
- **Gemeinsame Zustände**: was alle Worktrees über einen festen Pfad lesen. Wer es
  ändert, arbeitet im Hauptbaum und allein.
- **Nach einem Merge neu erzeugen**: Kommandos.
- **Tabu-Domänen** und wer sie freigibt.
- **Secrets-Scan** vor dem Commit.
- **Kontextgrenze** und wie sie gemessen wird.
- **Scratch-Ort** für Worker und Prüfer.
- **Glossar**: `GLOSSARY.md`, falls vorhanden; geklärte Begriffe gelten für alle.
- **Messwerte**: Ticketgrössen und Bahnenzahl, die sich hier bewährt haben.

Fehlt etwas davon, gilt die sichere Annahme: erzeugte Ausgaben kopieren statt
verknüpfen, Scratch in einem nicht versionierten Projektordner.

## 2 Kommandos

`S` ist der `scripts`-Ordner dieses Skills. Im Worktree liegt er als `.fabrik/bin`.

**Anlegen** (Ticket liegt in `.fabrik/tickets/<ID>.md` im Hauptbaum):

```bash
$S/beruehrung.sh .fabrik/tickets/T1.md .fabrik/tickets/T2.md …
$S/wt-neu.sh T1                 # Worktree, Zweig t1, Verknüpfungen, Kopien, Ticket, Write-Set
$S/wt-neu.sh --weiter T1 T4     # nächstes Ticket derselben Bahn im selben Worktree
```

**Nach dem Lauf des Workers**:

```bash
$S/wt-pruefen.sh T1             # ohne ID: alle offenen Worktrees, je eine Zeile
```

`BEANSTANDET: ausserhalb:<pfad>` heisst: zurück an den Worker oder Write-Set per Nachtrag
erweitern, nachdem du die Berührung geprüft hast. Nie stillschweigend durchwinken.

`SIGNAL`-Zeilen nennen Entscheide, die in der Änderung stecken (Abhängigkeit, Migration, gelöschter
oder übersprungener Test …). Was «NICHT GEMELDET» ist, behandelst du nach `fragen.md` Abschnitt 6.

**Nach der Abnahme**, im Worktree:

```bash
git add -A && git add -f .fabrik/tickets/<ID>.md    # -f, falls das Projekt .fabrik/ ignoriert
git diff --cached | grep -nEi '<muster des secrets-scans>'   # muss leer sein
git commit -q -m "<ID>: <was>"
```

**Zusammenführen**, eine Bahn nach der anderen:

```bash
cd <wt>
git merge --no-edit main        # nur wenn main sich bewegt hat
#   Listen/Logs  → beide Einträge behalten, Marken entfernen, git add, git commit
#   alles andere → Ticket <ID>-merge an den Spezialisten, danach neue Abnahme
.fabrik/bin/gate.sh voll -- <volles gate>
.fabrik/bin/wt-mergen.sh <ID> "Merge <ID>: <was>"    # sagt in einer Zeile, was fehlt
cd <haupt> && <ausgaben neu erzeugen>
git worktree remove <wt> && git branch -d <zweig>
```

Hat die Bahn noch Tickets, bleibt der Worktree stehen: `wt-mergen.sh` zieht den Zweig auf
main nach, weiter geht es mit `wt-neu.sh --weiter`. Aufgeräumt wird nach dem letzten.

Weigert sich `git worktree remove`, liegt dort noch etwas Unversioniertes. Zuerst
ansehen, erst dann `--force`. Verdikte und Berichte, die bleiben sollen, vorher an den
Scratch-Ort kopieren: Sie liegen in `.fabrik/` und gehen mit dem Worktree.

**Warum so**: Der Zweig enthält main bereits, wenn das Gate läuft. Der Merge erzeugt
deshalb genau den geprüften Inhalt, und main ist zu keinem Zeitpunkt rot. Zieht main
zwischendurch weiter, verlangt `wt-mergen.sh` einen neuen Durchgang.

**Werkstand**: Gate und Verdikt gelten für einen Inhalt, nicht für einen Zeitpunkt.
Die Skripte vergleichen eine Prüfsumme über alle Dateien ausser `.fabrik/`. Ein Commit
ändert sie nicht, jede Codeänderung schon.

`wt-mergen.sh` erkennt nicht, ob beim Hineinmergen von main ein Konflikt von Hand
gelöst wurde. Dass dann eine neue Abnahme nötig ist (Regel 10), musst du selbst einhalten.

**Sperre** (`sperre.py`, läuft als Hook der Rollen von selbst): hält Umsetzer und Spezialist im
Write-Set, verbietet allen Rollen schreibendes git (der Bahnführer darf committen) und verdeckt
Prüffälle vor dem Umsetzer und den Bericht vor dem Prüfer. Sie sieht keine Dateien, die ein Skript
oder eine Umleitung schreibt; `wt-pruefen.sh` bleibt darum Pflicht. Sperrt sie zu Unrecht, erweiterst
du das Write-Set oder machst den Schritt selbst und notierst den Fall in `docs/fabrik.md`. Liegen die
Rollen nur im Projekt (`.claude/agents`), laufen die Hooks erst, wenn der Ordner in Claude Code als
vertrauenswürdig bestätigt ist.

**Messung** (`messen.py`, ebenfalls als Hook): je Agentenlauf eine Zeile in `.fabrik/messung.tsv`.
`$S/messen.py bericht` zeigt je Ticket und Rolle Läufe, Nacharbeit, Tokens und Agentenzeit. Die Zeiten
gleichzeitiger Agenten überlappen; ihre Summe ist nicht die Wartezeit. Beide brauchen `python3`.

## 3 Abgleich als Arbeitsblatt

```
Anlass: <Entscheid / Merge von X / «betrifft andere»>
Worktree <ID-1>: betrifft?  nein | Nachtrag | main holen | Folgeticket | Bahn ändern
Worktree <ID-2>: …
Wartende Tickets: wird eines frei? wird eines hinfällig?
```

Ergebnis in `.fabrik/state.json`. Wer «nein» hat, bekommt keine Nachricht.

## 4 Typische Fallen

- **Arbeitsordner springt zurück.** Ein Subagent startet im Ordner der Hauptsitzung, und
  `cd` gilt nur für das eine Kommando. Darum absolute Pfade bei Dateien und
  `cd <worktree> && …` in jedem Kommando. `wt-pruefen.sh` meldet einen veränderten
  Hauptbaum.
- **`isolation: worktree` von Claude Code** nicht zusätzlich einschalten. Es legt je
  Agent einen eigenen Baum an, standardmässig vom Stand auf dem Server statt von deinem
  lokalen main; Umsetzer und Prüfer sähen dann verschiedene Bäume.
- **Agent Teams** sind für diesen Ablauf nicht nötig. Sind sie eingeschaltet, startet
  Claude Code benannte Agenten als Teammitglieder, die einander schreiben können.
- **Automatisch zusammengeführt heisst nicht richtig.** Eine neue Prüfung aus Ticket A
  und neue Zeilen aus Ticket B können sich widersprechen, ohne dass git etwas meldet.
- **Verknüpfte Abhängigkeiten** (`node_modules`, `.venv`): Ändert ein Ticket sie, ändert
  es sie für alle. Solche Tickets installieren selbst und laufen allein.
- **Verknüpfte Arbeitsordner**: Skripte dort laden Code über einen relativen Pfad aus dem
  Hauptbaum. Worktree mit absolutem Pfad laden.
- **Der Prüfer vergleicht gegen den falschen Stand.** Basis steht in `.fabrik/basis`; main
  ist inzwischen weiter.
- **Der Bau in main ist alt.** Worker bauen in ihren Kopien; der Mensch öffnet main.
- **Grüne Tests, weil die Tests geändert wurden.** Der Prüfer liest Teständerungen
  genauer als Code.
- **Halbfertige gemeinsame Zustände.** Wer eine nicht versionierte Datei ändert und nicht
  fertig wird, stellt die Sicherung zurück und meldet es.
