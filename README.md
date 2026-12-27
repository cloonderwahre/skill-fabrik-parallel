# Fabrik parallel

Ein Skill für [Claude Code](https://code.claude.com/docs/en/overview), der grössere Programmieraufgaben
wie eine kleine Fabrik abarbeitet: Claude plant als **Lead**, zerlegt das Vorhaben in prüfbare Tickets,
lässt unabhängige Teile gleichzeitig in eigenen Git-Worktrees bauen und bringt nur nach `main`, was ein
unabhängiger Prüfer abgenommen hat. Du steuerst, die Agenten führen aus.

> **Stand:** Der Skill ist fertig beschrieben, aber noch nicht in einem echten Projektlauf mit Agenten
> erprobt. Tempo und Tokenverbrauch sind nicht gemessen. Beginne mit einem überschaubaren Vorhaben.

**Inhalt:** [Was er macht](#was-der-skill-macht) · [Wie er funktioniert](#wie-es-funktioniert) ·
[Installieren](#installieren) · [Anwenden](#anwenden) · [Projektwerte](#projektwerte-docsfabrikmd) ·
[Dateien](#wo-was-liegt) · [Probleme](#wenn-etwas-nicht-geht)

## Was der Skill macht

| Funktion | Was du davon hast |
|---|---|
| **Sinnvoll schneiden** | Jedes Ticket liefert ein prüfbares Verhalten, samt Tests. Zu Grosses wird geteilt, zu Kleines zusammengelegt. |
| **Parallel, wo es trägt** | Nur was sich nicht berührt, läuft gleichzeitig. Lohnt es sich nicht, arbeitet der Skill nacheinander. |
| **Blind abnehmen** | Der Prüfer kennt Auftrag und Änderung, aber nicht die Begründung dessen, der gebaut hat. |
| **Sauber mergen** | Geprüft wird vor `main`. Ein Skript merged nur, wenn Abnahme und Tests genau zu diesem Stand gehören. |
| **Verständlich fragen** | Jede Frage kommt mit Titel, kurzer Erklärung, Möglichkeiten und Empfehlung. |
| **Entscheide festhalten** | Alle Entscheide stehen in einer Datei, auch jene, die der Lead ohne dich getroffen hat, mit dem Weg zurück. |
| **Kontext sparen** | Inhalte stehen in Dateien, Nachrichten enthalten nur Status, Risiken und Pfade. |

**Geeignet** für Vorhaben über mehrere Dateien, Schritte oder Fachbereiche. **Nicht geeignet** für kleine
Änderungen an einer einzelnen Datei: Mehrere Agenten brauchen deutlich mehr Tokens als einer.

## Wie es funktioniert

### Der Ablauf im Ganzen

Blau ist, was bei dir liegt.

```mermaid
flowchart TD
    A(["Du beschreibst das Vorhaben"]) --> B["Fragen jetzt klären<br/>oder laufend?"]
    B --> C["Aufklärung<br/>Agenten lesen den Code"]
    C --> D["Schnitt<br/>Tickets und Bahnen"]
    D --> E["Ticketprobe<br/>Lücken und Widersprüche suchen"]
    E --> F{"Gibst du<br/>den Plan frei?"}
    F -- "Änderung" --> D
    F -- "ja" --> G["Fundament-Ticket, falls nötig<br/>gemeinsame Schnittstellen zuerst"]
    G --> H1["Bahn A<br/>eigener Worktree"]
    G --> H2["Bahn B<br/>eigener Worktree"]
    G --> H3["Bahn C<br/>eigener Worktree"]
    H1 --> I["Merge nach main<br/>eine Bahn nach der anderen"]
    H2 --> I
    H3 --> I
    I --> J["Rundenabnahme<br/>passt alles zusammen?"]
    J --> K(["Bericht an dich"])

    classDef mensch fill:#1f6feb,stroke:#0b3d91,color:#ffffff
    class A,B,F,K mensch
```

Eine **Bahn** ist eine Reihe von Tickets, die nacheinander im selben Worktree laufen. Verschiedene Bahnen
laufen gleichzeitig, zu Beginn höchstens vier. Die Rundenabnahme gibt es, wenn mindestens zwei Bahnen Code
geändert haben.

### Der Weg eines Tickets

```mermaid
flowchart TD
    T["Ticket im Worktree"] --> P["Prüffälle schreiben<br/>bei mittleren, grossen und heiklen Tickets,<br/>für den Umsetzer unsichtbar"]
    P --> U["Umsetzer baut<br/>Code und Tests"]
    U --> M{"Mechanische<br/>Prüfung"}
    M -- "OK" --> V{"Blinde<br/>Abnahme"}
    V -- "bestätigt" --> C["Commit auf dem Zweig"]
    C --> G{"main hereinholen,<br/>volles Gate"}
    G -- "grün" --> Z(["Merge nach main"])
    M -- "beanstandet" --> R["Nacharbeit<br/>höchstens zweimal selbst,<br/>dann ein Spezialist"]
    V -- "zurückgewiesen" --> R
    G -- "rot" --> R
    R -- "neu prüfen" --> M
    R -- "gescheitert" --> Q["Frage an dich"]
    V -- "fraglich" --> Q
    Q -- "Antwort" --> U

    classDef mensch fill:#1f6feb,stroke:#0b3d91,color:#ffffff
    class Q mensch
```

- **Gate** heisst das Prüfkommando deines Projekts, zum Beispiel Tests, Typprüfung und Lint.
- **Alle Tests teilen sich eine Warteschlange.** Zwei Läufe gleichzeitig sind die Vorgabe, das volle Gate
  läuft allein. Es bleibt vor jedem Merge Pflicht.
- Die **mechanische Prüfung** stellt fest, ob nur erlaubte Dateien geändert wurden und das Gate grün ist.
- **Heikle Tickets** (Rechenregeln, Datenmigration, Sicherheit, Nebenläufigkeit) bekommen zwei Prüfer. Einer
  prüft gegen den Auftrag, der andere sucht nur, wie man das Ergebnis zum Scheitern bringt.
- Findet die Abnahme Fehler, die das Ticket nicht verletzen, werden sie vor dem Merge behoben und
  nachgeprüft. Kleinigkeiten kommen in ein Sammelticket.

### Wer was macht

```mermaid
flowchart TD
    Mensch(["Du<br/>Ziel, Freigabe, Entscheide"]) <--> Lead["Lead<br/>plant, schneidet, merged"]
    Lead --> BF["Bahnführer<br/>nur bei langen Bahnen"]
    Lead --> Direkt["Umsetzer, Spezialist, Prüfer<br/>für kurze Bahnen"]
    Lead --> Lesen["Kundschafter, Aufklärer<br/>nur lesend"]
    BF --> Team["Umsetzer, Spezialist, Prüfer<br/>seiner Bahn, nacheinander"]

    classDef mensch fill:#1f6feb,stroke:#0b3d91,color:#ffffff
    class Mensch mensch
```

| Rolle | Modell | Aufgabe |
|---|---|---|
| Lead | Modell deiner Sitzung | Ziel, Schnitt, Entscheide, Merge. Schreibt selbst keinen Code. |
| `fabrik-bahnfuehrer` | Opus | Führt eine Bahn ab drei Tickets, wenn daneben andere Bahnen laufen. |
| `fabrik-umsetzer` | Opus | Baut ein Ticket samt Tests. |
| `fabrik-spezialist` | Opus | Heikles, zweite Anläufe und Merge-Konflikte. |
| `fabrik-pruefer` | Opus | Schreibt Prüffälle und nimmt blind ab. |
| `fabrik-aufklaerer` | Sonnet | Versteht Zusammenhänge und prüft, was sich berührt. |
| `fabrik-kundschafter` | Haiku | Sucht, zählt und listet auf. |

Die Agenten schreiben einander nicht. Alles, was mehrere Bahnen betrifft, läuft über den Lead.

### Wer was entscheidet

| Entscheid | Wer |
|---|---|
| Fachliche Regeln, Umfang, Unumkehrbares, Sicherheit, neue dauerhafte Prüfungen | Immer du |
| Technisches, das leicht umkehrbar und von aussen nicht sichtbar ist | Der Lead. Du siehst es danach unter «Ohne dich entschieden». |
| Einzelheiten innerhalb des erlaubten Spielraums (eng, normal, frei) | Der Agent, der baut. Er meldet, was er selbst gesetzt hat. |

Was von einer offenen Frage abhängt, wartet. Alles andere läuft weiter.

## Installieren

**Voraussetzungen**

- Claude Code auf deinem Rechner, mit Zugang zu Opus, Sonnet und Haiku
- `git` ab Version 2.20 und `bash`
- `python3` (ab 3.8) für Gate, Schreibsperre und Messung.

Die Skripte sind für Linux und macOS geschrieben, auf macOS aber noch nicht getestet. Für Windows ist
nichts vorgesehen; am ehesten geht es in WSL.

**Für alle deine Projekte**

```bash
git clone https://github.com/cloonderwahre/skill-fabrik-parallel.git
cd skill-fabrik-parallel
bash fabrik-parallel_v1/scripts/installieren.sh
```

Das Skript kopiert den Skill nach `~/.claude/skills/fabrik-parallel` und die sechs Rollen nach
`~/.claude/agents`. Starte danach eine neue Claude-Code-Sitzung.

**Prüfen, ob es geklappt hat:** Gib in Claude Code `/skills` ein. `fabrik-parallel` muss in der Liste stehen.
Die Rollen siehst du mit `ls ~/.claude/agents/fabrik-*.md`; es sind sechs Dateien.

<details>
<summary>Rollen zusätzlich in ein Projekt legen</summary>

```bash
bash fabrik-parallel_v1/scripts/installieren.sh --projekt /pfad/zum/projekt
```

Das legt die Rollen auch nach `/pfad/zum/projekt/.claude/agents`. Der Skill selbst bleibt in deinem
Benutzerordner; wer das Projekt sonst noch benutzt, muss ihn ebenfalls installieren. Bestätige den
Projektordner in Claude Code als vertrauenswürdig, sonst laufen Sperre und Messung dieser Rollen nicht.

</details>

<details>
<summary>Aktualisieren und entfernen</summary>

Aktualisieren, im geklonten Ordner:

```bash
git pull
bash fabrik-parallel_v1/scripts/installieren.sh
```

Eigene Änderungen an den installierten Dateien werden dabei überschrieben.

Entfernen:

```bash
rm -r ~/.claude/skills/fabrik-parallel
rm ~/.claude/agents/fabrik-{aufklaerer,bahnfuehrer,kundschafter,pruefer,spezialist,umsetzer}.md
```

</details>

## Anwenden

Dein Projekt muss ein Git-Repository mit dem Hauptzweig `main` sein, und es darf nichts Uncommittetes
herumliegen. Öffne Claude Code im Projektordner.

**1. Vorhaben beschreiben.** Ruf den Skill direkt auf und sag, was am Ende gelten soll:

```text
/fabrik-parallel Offerten sollen einen Mindestpreis je Position haben. Er gilt in der
Berechnung, wird in der Oberfläche angezeigt und steht im PDF-Export.
```

Claude kann den Skill auch von selbst wählen, etwa wenn du «Fabrik-Modus», «Worktrees» oder «Tickets»
erwähnst. Mit dem direkten Aufruf bist du sicher.

**2. Projektwerte anlegen, nur beim ersten Mal.** Fehlt `docs/fabrik.md`, legt der Lead die Datei
[mit dir zusammen](#projektwerte-docsfabrikmd) an.

**3. Art der Fragen wählen.** Der Lead fragt, ob du offene Fragen jetzt in einer Runde klären oder laufend
beantworten willst. Bei grossen und heiklen Vorhaben empfiehlt er die Runde, sonst laufend.

**4. Fragen beantworten.** Sie sehen immer gleich aus:

> ❓ **1. Soll der Mindestpreis auch für Rabatte gelten?**
> Heute kann ein Rabatt den Preis beliebig senken. Bei einem Mindestpreis von 100.00 und 20 % Rabatt auf
> 110.00 ergäbe das 88.00.
> - **a)** Ja. Der Preis bleibt bei 100.00, der Kunde erhält weniger Rabatt.
> - **b)** Nein. Der Kunde zahlt 88.00, der Mindestpreis gilt nur vor dem Rabatt.
>
> ➡️ **Empfehlung: a.** Sonst lässt sich der Mindestpreis mit jedem Rabatt umgehen.

Du antwortest kurz, zum Beispiel «1 a, 2 b», oder mit «ja» für alle Empfehlungen. Eine neue dauerhafte
Prüfung musst du immer einzeln bestätigen.

**5. Plan freigeben.** Du siehst, welche Tickets es gibt, was gleichzeitig läuft und was worauf wartet. Vor
deiner Freigabe wird nichts gebaut.

**6. Laufen lassen und steuern.** Der Lead meldet sich, wenn er einen Entscheid braucht, ein Meilenstein
erreicht ist oder etwas klemmt. Du kannst jederzeit in eigenen Worten eingreifen:

```text
Halt die Bahn mit dem Export an.
Zieh die Oberfläche vor.
Gib den Agenten bei der Berechnung nur engen Spielraum.
Entscheid 3 ändern: doch Möglichkeit b.
```

**7. Bericht lesen.** Am Ende steht, was gemergt und geprüft ist, was offen bleibt und was ohne dich
entschieden wurde, dazu die Messung je Ticket.

**In einer neuen Sitzung weitermachen:** Der Stand liegt in Dateien. Ruf den Skill im selben Projekt wieder
auf, zum Beispiel mit `/fabrik-parallel Mach dort weiter, wo die letzte Sitzung aufgehört hat.` Lass nie
zwei Fabrik-Sitzungen gleichzeitig im selben Repository laufen.

## Projektwerte: `docs/fabrik.md`

Der Skill kennt dein Projekt nicht. Was besonders ist, steht in dieser Datei, möglichst unter 80 Zeilen.
Ein Beispiel für ein Node-Projekt:

```markdown
# Fabrik: Projektwerte
- Betroffene Tests: `npx vitest run --changed`
- Gate schnell: `npm run lint && npm run test:unit` (rund 20 s)
- Gate voll: `npm run check` (rund 4 min)
- Einrichten im Worktree: `npm ci`
- Laufzeit je Worktree: Port 3000 + Platz × 10
- Nach einem Merge neu erzeugen: `npm run build`
- Tabu ohne Freigabe: `src/zahlung/`, Datenmigrationen
- Secrets-Scan: Muster `api[_-]?key|secret|password`
- Scratch-Ort: `tmp/fabrik/` (nicht versioniert)
```

Braucht ein Worktree Dateien, die nicht in Git liegen, trägst du sie im Hauptordner ein, ein Pfad je Zeile:
in `.fabrik/worktree-links`, was nur gelesen wird, und in `.fabrik/worktree-copies`, was Läufe verändern
(oder kleine Konfiguration wie `.env`). Alle möglichen Werte stehen in
[worktrees.md](fabrik-parallel_v1/references/worktrees.md).

### RAM und CPU einstellen

Meist brauchst du nichts einzustellen: Der Skill begrenzt gleichzeitige Tests und startet eine weitere Bahn
nur, wenn genug RAM frei ist. Willst du etwas ändern, leg im Hauptordner `.fabrik/last.conf` an:

```text
PLAETZE=1              # gleichzeitige Testläufe (Vorgabe 2)
KERNE=6                # Kerne für alle Tests zusammen (Vorgabe: alle minus einen)
WIEDERVERWENDEN=nein   # wenn deine Tests eine Datenbank oder das Netz brauchen
```

Benutzt du Jest, gib ihm die Grenze mit: `npx jest --maxWorkers=$FABRIK_KERNE`. Was die Tests gebraucht
haben, zeigt der Abschlussbericht. Alle Werte: [worktrees.md](fabrik-parallel_v1/references/worktrees.md), Abschnitt 3.

## Wo was liegt

**In deinem Projekt**, angelegt vom Skill:

| Ort | Inhalt |
|---|---|
| `docs/fabrik-entscheide.md` | Alle Entscheide: offen, ohne dich getroffen, entschieden |
| `docs/fabrik-uebergabe.md` | Stand für die nächste Sitzung |
| `docs/fabrik-lauf.md` | Kurzer Verlauf |
| `GLOSSARY.md` | Nur Begriffe, die geklärt werden mussten |
| `.fabrik/` | Tickets und Arbeitsdateien der Fabrik |
| `../<projekt>-wt/` | Die Worktrees, neben deinem Projektordner |

**In diesem Repository:**

| Ort | Inhalt |
|---|---|
| [SKILL.md](fabrik-parallel_v1/SKILL.md) | Die Anleitung für den Lead, mit allen harten Regeln |
| [references/](fabrik-parallel_v1/references) | Einzelheiten zu [Schnitt](fabrik-parallel_v1/references/schnitt.md), [Tickets](fabrik-parallel_v1/references/tickets.md), [Worktrees](fabrik-parallel_v1/references/worktrees.md), [Fragen](fabrik-parallel_v1/references/fragen.md) und [Kommunikation](fabrik-parallel_v1/references/kommunikation.md) |
| [agents/](fabrik-parallel_v1/agents) | Die sechs Rollen |
| [scripts/](fabrik-parallel_v1/scripts) | Installation, Worktrees, Gate, Prüfung, Merge, Sperre und Messung |
| [Recherche](docs/recherche-2026-12.md) | Quellen und Begründungen |

## Wenn etwas nicht geht

| Was du siehst | Was hilft |
|---|---|
| `/fabrik-parallel` ist unbekannt | Neue Sitzung starten oder `/reload-skills` eingeben. Prüfen, ob `~/.claude/skills/fabrik-parallel/SKILL.md` existiert. |
| In einer Cloud-Sitzung fehlt der Skill | Der Benutzerordner deines Rechners wird dort nicht geladen. Benutz Claude Code lokal. |
| Der Lead sagt, die Rollen fehlen | `installieren.sh` nochmals ausführen und eine neue Sitzung starten. |
| `Hauptbaum nicht sauber` | Offene Änderungen im Projektordner committen oder wegräumen. |
| `NICHT GEMERGT …` | Die Zeile nennt, was fehlt, etwa eine Abnahme oder ein grünes Gate. Der Lead holt es nach. |
| `BAHN NEIN …` | Das RAM reicht nicht für eine weitere Bahn, oder Tests warten schon länger, als sie laufen. Der Lead schliesst zuerst eine offene ab. |
| `GATE BESETZT` | Kein Testplatz wurde rechtzeitig frei. Der Agent startet nochmals. |
| Rechner bleibt überlastet | `PLAETZE=1` in `.fabrik/last.conf` setzen und Claude Code aktualisieren. |
| `FABRIK-SPERRE` | Ein Agent wollte ausserhalb seines Bereichs schreiben oder etwas Verdecktes lesen. Der Lead klärt es. |
| Bahnführer meldet «Verschachtelung aus» | `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` steht auf `1`. Entfernen oder auf mindestens `2` setzen. |
| Nach einem Abbruch sind Worktrees offen | Nichts löschen. Skill neu aufrufen; der Lead nimmt die Arbeit wieder auf. |

Die Sperre fängt Versehen ab, sie ist kein Sicherheitskäfig. Welche Befehle Claude Code ohne Rückfrage
ausführt, bestimmst du weiterhin mit deinen Berechtigungen in Claude Code.

## Lizenz

[MIT](LICENSE)
