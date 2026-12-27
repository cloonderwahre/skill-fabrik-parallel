# Recherche: parallele Orchestrierung von Coding-Agenten

Stand 22.12.2026. Berücksichtigt sind nur Quellen ab dem 22.12.2025; die Claude-Code-Doku
wird laufend nachgeführt und wurde an diesem Tag gelesen. Die Fachartikel auf arXiv sind
Vorabdrucke. Blogs von Anbietern haben ein Eigeninteresse.

## Was Anthropic empfiehlt

| Aussage | Quelle | Im Skill |
|---|---|---|
| Mehrere Agenten brauchen typisch 3- bis 10-mal so viele Tokens. Sie lohnen sich bei überlaufendem Kontext, echter Parallelität und Spezialisierung. | [Multi-agent systems: when to use them](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them), 23.01.2026 | Rechnung «lohnt sich parallel?» vor jedem Schnitt |
| Nach Kontext schneiden, nicht nach Tätigkeit. Wer baut, schreibt auch die Tests; sonst «stille Post». | dieselbe | Schnittregel 1; Bahnführer nur bei langen Bahnen; das Ticket geht unverändert durch alle Ebenen |
| Prüf-Agenten erklären zu früh den Sieg. Konkrete Kriterien und Negativtests helfen. | dieselbe | Prüfer: jedes Kriterium belegt oder «nicht geprüft» |
| Mit Orchestrator und Subagenten beginnen, andere Muster erst bei Bedarf. | [Coordination patterns](https://claude.com/blog/multi-agent-coordination-patterns), 10.04.2026 | Muster beibehalten |
| Vor dem Bau festlegen, was «fertig» heisst. Agenten verständigen sich über Dateien. Prüfer sind ab Werk zu nachsichtig. Gerüst bei neuen Modellen neu hinterfragen. | [Harness design](https://www.anthropic.com/engineering/harness-design-long-running-apps), 24.03.2026 | Ticketprobe; Dateien statt Nachrichten |
| Testausgaben auf wenige Zeilen beschränken, Rest ins Log; Claude hat kein Zeitgefühl. | [Building a C compiler](https://www.anthropic.com/engineering/building-c-compiler), 05.02.2026 | `gate.sh` |
| 3 bis 5 Agenten zu Beginn; zu kleine Aufgaben fressen den Nutzen durch Koordination, zu grosse laufen zu lange ohne Kontrolle; jeder besitzt andere Dateien. | [Agent teams](https://code.claude.com/docs/en/agent-teams) | Grössentabelle; höchstens vier Schreibende zu Beginn |
| Subagenten dürfen verschachteln (drei Ebenen), laden `CLAUDE.md` selbst, starten im Ordner der Hauptsitzung, `cd` bleibt nicht. `effort` je Rolle einstellbar. | [Subagents](https://code.claude.com/docs/en/sub-agents) | Ebene Bahnführer; kein doppeltes Lesen; `cd <wt> && …`; Effort je Rolle |
| `isolation: worktree` zweigt standardmässig vom entfernten Hauptzweig ab. | [Worktrees](https://code.claude.com/docs/en/worktrees) | Eigene Worktrees; Falle dokumentiert |
| Fortgesetzte Subagenten können ihren Cache weiter nutzen (Vorgabe: fünf Minuten). | [Prompt caching](https://code.claude.com/docs/en/prompt-caching) | Tabelle «fortsetzen oder frisch» |
| Wer Prüfer bittet, Probleme zu finden, bekommt immer welche. Stil ausschliessen. | [Best practices](https://code.claude.com/docs/en/best-practices) | Prüfer: nur belegte Befunde |
| Opus 5.5: `medium` ist Vorgabe; `xhigh` nur, wo es messbar nützt. | [Prompting Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5) | Bauen und Prüfen `high`, nur Spezialist `xhigh` |

## Wie andere es machen

| Aussage | Quelle | Im Skill |
|---|---|---|
| Nach Zusammenhang statt nach Dateien aufteilen und viel benutzte Dateien («hubs») herauslösen: bis 14 % höhere Bestehensquote, bis 2.1-mal schneller, bis 35 % günstiger. | [Co-Coder](https://arxiv.org/abs/2606.00953), 31.05.2026 | Fundament-Ticket; `beruehrung.sh` meldet Naben |
| Nur parallelisieren, wenn seriell deutlich teurer wäre als längste Aufgabe plus Abgleich (dort Faktor 1.9). Gemeinsame Konventionen vorher festschreiben. | [SquidAgent](https://arxiv.org/html/2610.08647), 2026 | Nutzen-Rechnung; Block SCHNITTSTELLE |
| Widersprechen sich zwei Aufträge, bestehen parallele Agenten in 16 % der Fälle, nacheinander 54 %, ein einzelner Agent 62 %. Nachrichten zwischen Agenten helfen wenig, rund ein Drittel wird nie gelesen. | [ParallACT](https://arxiv.org/abs/2611.00314), 30.10.2026 | Widersprüche nie parallel; Worker schreiben sich nicht |
| Eine Rundungsregel, die zwischen zwei Agenten lag und niemandem gehörte, scheiterte in zehn von zehn Läufen. Dateien statt Nachrichten sparten bei verteilten Aufgaben rund 42 % Ausgabe-Tokens, bei verketteten kosteten sie 10 bis 17 % mehr. | [When Agents Coordinate](https://arxiv.org/abs/2608.16801), 2026 | Jede Schnittstelle hat einen Eigentümer |
| Planer, Unterplaner, Worker; Worker sprechen nicht miteinander; eine Übergabe mit Abweichungen und Bedenken. | [Self-driving codebases](https://cursor.com/blog/self-driving-codebases), 05.02.2026 | Bahnführer; Pflichtzeilen in der Rückmeldung |
| Keine zwei Teilbäume dürfen dieselbe Entwurfsfrage beantworten. Neutraler Dritter löst Konflikte. Verschiedene Prüfblicke ergänzen sich, und Prüfen kostet viel weniger als Bauen. | [Swarm economics](https://cursor.com/blog/agent-swarm-model-economics), 20.07.2026 | Schnittregel; Spezialist bei Konflikten; zweiter Blick «Bruch» |
| Saubere Merges können inhaltlich falsch sein. Integration vor main prüfen, einzeln nacheinander; Laufzeit je Worktree trennen; zwei bis drei schreibende Agenten. | [Parallel agent conflicts](https://flaviocopes.com/parallel-agent-conflicts/), 11.12.2026 | `wt-mergen.sh`; Platznummer |
| Mehr Agenten verschieben den Engpass zur Abnahme. | [digital opua](https://digital-opua.ch/en/blog/agent-orchestration-patterns), 27.07.2026; [Agentic Code Review](https://addyo.substack.com/p/agentic-code-review), 16.06.2026 | «Fertigstellen geht vor Neubeginn»; Prüfaufwand nach Risiko |

## Die zwei Artikel von Spacebase

**[Building our own software dark factory](https://notes.spacebase.org/posts/building-our-own-software-dark-factory/)**, 15.04.2026. «Humans steer. Agents execute.»

- Der Mensch setzt je Aufgabe den Umfang, von sehr eng bis «yolo» → **Spielraum** je Ticket
  und Bahn (eng, normal, frei).
- Jeder Lauf endet in einem von drei Zuständen: an den Menschen mit Begründung, später
  nochmals, oder gemergt → Statuskontrakt; Fragen nennen, was wartet.
- Regeln gehören in die Projektanweisung, damit sie überall gelten → dauerhafte Entscheide
  werden für `CLAUDE.md` vorgeschlagen.
- Zu bevormundende Skripte scheiterten an Sonderfällen → die Skripte prüfen nur Tatsachen;
  der Lead darf den Schritt mit denselben Bedingungen von Hand machen.
- Ein eigenes Entscheid-Log beschreibt der Artikel nicht. `docs/fabrik-entscheide.md` ist
  eine eigene Ergänzung.

**[How we're using AI to build software](https://notes.spacebase.org/posts/how-were-using-ai-to-build-software/)**, 15.06.2025. Älter als ein Jahr und nach der
Vorgabe dieser Recherche überholt. Gelesen, aber keine Änderung stützt sich darauf.

## Bewusst nicht übernommen

- **Günstigere Modelle zum Schreiben.** Cursor erreichte damit gleiche Testergebnisse bei
  weit tieferen Kosten, aber mit einer sehr vollständigen Testsuite. Ohne Messung an eigenen
  Projekten wäre das ein Qualitätsrisiko.
- **Kleine Fehlerquote in main hinnehmen** (Cursor, Februar 2026). Widerspricht der Vorgabe.
- **Agent Teams.** Experimentell, teurer, und die Nachrichten untereinander bringen laut
  ParallACT wenig.
- **Dynamic Workflows.** Stark bei vielen gleichartigen Schritten, aber ohne Rückfragen
  während des Laufs. Das passt nicht zur Steuerung durch den Menschen.

## Eigene Festlegungen ohne Quelle

Die Zahlen der Grössentabelle, die Schwelle 1.5 der Nutzen-Rechnung, die Grenze von drei
Tickets für den Bahnführer und die Zuordnung der Effort-Stufen sind begründete Startwerte,
keine Messwerte. Sie gehören je Projekt überprüft (`docs/fabrik.md`, «Messwerte»).

## Zweite Runde vom 22.12.2026

Von Flurin ausgewählt: Vorschläge 1 bis 6 und 9 bis 12. Die Zahlen stammen aus fremden
Messungen; am Fabrik-Skill selbst ist noch nichts gemessen.

| Änderung | Grundlage |
|---|---|
| Bauen `medium`, Heikles und Prüfen `high`, Suchen mit Haiku `medium` | [Opus 5.6](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6), [Effort](https://platform.claude.com/docs/en/build-with-claude/effort); [ravenseat](https://github.com/cloonderwahre/ravenseat/tree/main/plugin/agents) teilt gleich auf |
| Prüfer meldet alles, gefiltert wird danach je Nummer | [Prompting Opus 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5), [arXiv 2610.13668](https://arxiv.org/html/2610.13668), [multi](https://github.com/cloonderwahre/multi/blob/main/evals/RESULTS.md): Prüfer fanden 5 von 8 Fehlern, der Bericht nannte 3. Abweichend von multi verwirft ein Zweifel den Befund nicht |
| Prüffälle vor dem Bau, für den Umsetzer unsichtbar; «wird es benutzt?» | [arXiv 2605.21384](https://arxiv.org/html/2605.21384v1) |
| Sperre und Messung als Hooks der Rollen | [Hooks](https://code.claude.com/docs/en/hooks), [Subagents](https://code.claude.com/docs/en/sub-agents) |
| Entscheide mit Folgen und Abhängigkeiten | [Praxisbericht](https://wpnews.pro/news/i-let-my-coding-agents-decide-without-me-and-judged-them-afterwards) |
| «Liest:», riskanteste Annahme, stille Entscheide, Prüfung aus Fehler | ravenseat: [add-to-queue](https://github.com/cloonderwahre/ravenseat/blob/main/plugin/skills/add-to-queue/SKILL.md), [plan-quality](https://github.com/cloonderwahre/ravenseat/blob/main/plugin/docs/queue/plan-quality.md), [gate-from-incident](https://github.com/cloonderwahre/ravenseat/blob/main/plugin/skills/parallel-wave/references/gate-from-incident.md). Hier nur nach Bestätigung durch den Menschen |
| Fragerunden, Titel, Möglichkeiten, Empfehlung; Glossar | [grill-with-docs](https://github.com/mattpocock/skills/blob/main/skills/engineering/grill-with-docs/SKILL.md) mit [grilling](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md) und [domain-modeling](https://github.com/mattpocock/skills/blob/main/skills/engineering/domain-modeling/SKILL.md). Abweichung: Unabhängige Arbeit läuft weiter, und ob es zu Beginn eine Fragerunde gibt, wählt der Mensch |

Nicht übernommen: Sonnet für kleine Tickets (7), Sammelzweig je Runde (8), Prüfer eines
anderen Anbieters (13).

## Dritte Runde vom 27.12.2026: weniger RAM und CPU

Anlass: Mehr als vier Worktrees gleichzeitig überlasten den Rechner. Vorher wartete nur das volle Gate
in einer Schlange; schnelle Gates und die Tests der Prüfer liefen unbegrenzt nebeneinander.

| Änderung | Grundlage |
|---|---|
| Testprozesse begrenzen | [Jest](https://jestjs.io/docs/cli) und [Vitest](https://main.vitest.dev/config/maxworkers) nehmen je Lauf alle Kerne minus einen, [pytest-xdist](https://pytest-xdist.readthedocs.io/en/stable/distribution.html) mit `-n auto` alle; `VITEST_MAX_WORKERS` und `PYTEST_XDIST_AUTO_NUM_WORKERS` begrenzen das (nachgeprüft) |
| Beim Bauen nur betroffene Tests | [arXiv 2603.17973](https://arxiv.org/abs/2603.17973): Agenten, die die betroffenen Tests kennen, machten weniger kaputt (1.82 statt 6.08 %); kleine Stichprobe, andere Modelle. Das volle Gate vor dem Merge bleibt |
| Lead-Sitzung zwischen grossen Runden neu starten | [Claude Code: Troubleshooting](https://code.claude.com/docs/en/troubleshooting) |

Eigene Festlegungen ohne Quelle: zwei Plätze, 700 MB je Bahn, zwei Stunden Gültigkeit eines grünen Ergebnisses.
In Wegwerf-Repositories auf Linux geprüft; auf macOS und in einem echten Projektlauf noch nicht.
