# Worktrees: Projektwerte, Kommandos, Abgleich, Fallen

Schnitt und Berührungsanalyse stehen in `schnitt.md`.

## 1 Projektwerte

Der Skill ist projektneutral. Was je Projekt anders ist, steht in `docs/fabrik.md`,
unter etwa 80 Zeilen, weil jeder Worker die Datei liest:

- **Gate**: Kommando für das schnelle und das volle Gate, Dauer. Kein Watch-Modus.
- **Betroffene Tests**: Kommando, das nur die Tests zu geänderten Dateien ausführt (z. B.
  `vitest run --changed`, `jest --findRelatedTests <dateien>`, `pytest <testdateien>`).
- **Last** (`.fabrik/last.conf`): nur, was von der Vorgabe abweicht, siehe Abschnitt 3.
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

## 3 Last: Tests, RAM, CPU

Alle Testläufe aller Worktrees teilen sich wenige Plätze. Darum startet niemand Tests direkt:

| Aufruf | Wer, wann | Platz |
|---|---|---|
| `gate.sh test -- <kommando>` | Umsetzer beim Bauen: nur betroffene Tests | einer |
| `gate.sh schnell -- <kommando>` | Umsetzer vor der Abgabe | einer |
| `gate.sh abnahme -- <kommando>` | Prüfer: Prüffälle, Negativproben, eigene Tests | einer |
| `gate.sh voll -- <kommando>` | Lead vor jedem Merge, sonst nur, wenn das Ticket es verlangt | alle; läuft allein |

- **Prozesse**: Das Skript teilt die Kerne auf die Plätze auf und gibt den Tests tiefere Priorität. Vitest,
  pytest-xdist und Cargo halten sich von selbst daran. Jest braucht es im Kommando:
  `gate.sh voll -- sh -c 'npx jest --maxWorkers=$FABRIK_KERNE'`. Bei anderen Werkzeugen `$FABRIK_KERNE`
  an deren Schalter geben; steht im Projekt eine feste Zahl, geht sie vor.
- **Warten**: Ein Lauf kann in der Schlange stehen. Gib dem Kommando `timeout: 600000` oder starte es im
  Hintergrund. `GATE BESETZT` heisst nochmals starten, nicht am Skript vorbei testen.
- **Wiederverwendung**: Dasselbe Gate auf demselben Stand läuft nicht nochmals, höchstens zwei Stunden lang
  und nur nach Grün. Geänderter Code, Pakete, ignorierte Dateien oder Umgebungsvariablen machen es
  ungültig. **Was ausserhalb des Ordners liegt, sieht das Skript nicht.** Hängt das Gate an einer Datenbank
  oder am Netz, gehört `WIEDERVERWENDEN=nein` in `.fabrik/last.conf`. `--neu` erzwingt einen Lauf.
- **Dienste** (Dev-Server): `.fabrik/bin/lauf.py dienst -- <kommando>`, beenden mit `.fabrik/bin/lauf.py stopp`.
  Beim nächsten Ticket der Bahn und beim Merge enden sie von selbst. Vor dem Verwerfen eines Worktrees
  zuerst `stopp`. Nie Prozesse beenden, die du nicht gestartet hast.
- **Breite**: `lauf.py frei` rechnet aus freiem RAM und gemessenem Bedarf, ob eine weitere Bahn Platz hat;
  `wt-neu.sh` fragt es vor jeder weiteren. Es sagt auch nein, wenn Tests länger warten als laufen.
- **Messwerte**: `.fabrik/last.tsv`, ausgewertet mit `messen.py bericht`. Der RAM-Wert zählt gemeinsam
  genutzten Speicher mehrfach und liegt darum eher zu hoch.

Vorgaben für `.fabrik/last.conf` (im Hauptbaum, eine Zeile je Wert): `PLAETZE=2`, `KERNE` alle minus einen,
`RAM_JE_BAHN_MB=700` (Startwert, nicht gemessen), `RAM_RESERVE_MB` ein Zehntel, mindestens 1024. Ist der
Rechner trotzdem überlastet: zuerst `PLAETZE=1`.

## 4 Abgleich als Arbeitsblatt

```
Anlass: <Entscheid / Merge von X / «betrifft andere»>
Worktree <ID-1>: betrifft?  nein | Nachtrag | main holen | Folgeticket | Bahn ändern
Worktree <ID-2>: …
Wartende Tickets: wird eines frei? wird eines hinfällig?
```

Ergebnis in `.fabrik/state.json`. Wer «nein» hat, bekommt keine Nachricht.

## 5 Typische Fallen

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
