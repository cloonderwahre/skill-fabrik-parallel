# Entscheide: fragen, festhalten, weiterarbeiten

Der Mensch steuert, die Agenten führen aus. Er entscheidet zwischen anderen Arbeiten.
Jede Frage muss für sich allein verständlich sein und sich mit einem Buchstaben
beantworten lassen.

## 1 Wer entscheidet

| Art | Beispiele | Wer |
|---|---|---|
| Fachlich | Rechenregel, Rundung, was der Benutzer sieht, Bedeutung eines Feldes | Mensch |
| Unumkehrbar oder heikel | Datenmigration, Löschen, Tabu-Domäne, Sicherheit, neue Kosten, Veröffentlichung | Mensch |
| Umfang | Ticket streichen oder erweitern, Arbeit verwerfen, Abbruch | Mensch |
| Dauerhaft | neue automatische Prüfung, Regel für `CLAUDE.md` | Mensch |
| Technisch, umkehrbar, von aussen unsichtbar | Aufbau eines Moduls, Hilfsfunktion, Testaufteilung | Lead; «ohne dich entschieden» |
| Innerhalb des Spielraums | siehe `tickets.md` | Worker; meldet «SELBST GESETZT» |

Im Zweifel eine Zeile höher einordnen. Technisch ist ein Entscheid nur, wenn der Mensch
ihn später ohne Datenverlust und ohne Umbau anderer Tickets ändern kann.

**Tatsachen fragst du nie den Menschen.** Was in Code, Daten oder Doku steht, lässt du von
Kundschafter oder Aufklärer feststellen. Fragen, die ein Agent hat, gehen immer über dich
und kommen in derselben Form beim Menschen an.

## 2 Fragerunden

Denk dir die Entscheide als Baum: Manche werden erst sinnvoll, wenn andere beantwortet sind.

1. Sammle alle offenen Entscheide und wovon sie abhängen.
2. **Eine Runde enthält alle Fragen, deren Voraussetzungen geklärt sind**, und nur diese.
   Hängt eine Frage von einer anderen in derselben Runde ab, gehört sie in die nächste.
3. Reihenfolge: zuerst kaum Umkehrbares, dann was am meisten Arbeit freigibt.
4. Nach der Antwort: Log nachführen, Baum neu ansehen, nächste Runde.

**Wie gründlich vor dem Start:**

- **Gross oder heikel** (mehr als etwa fünf Tickets, oder ein Ticket mit RISIKO heikel):
  vollständig. Runde um Runde, bis kein Entscheid offen und nichts stillschweigend
  angenommen ist. Danach fasst du das gemeinsame Verständnis zusammen; der Mensch bestätigt
  es mit der Planfreigabe.
- **Sonst**: nur Fragen, deren Antwort das Ergebnis sichtbar ändert. Den Rest entscheidest du
  nach Abschnitt 1 und zeigst es.

Während des Baus kommen neue Fragen gesammelt als Runde, nicht einzeln. Blockiert eine alles,
geht sie sofort hinaus. Nichts fragen, was schon entschieden ist: zuerst im Log suchen lassen.

## 3 Form einer Frage

```
❓ **1. <Titel als Frage in normaler Sprache>**
<Zwei bis vier Sätze: Was ist heute, warum stellt sich die Frage, ein einfaches Beispiel.>
- **a)** <Möglichkeit>. <Folge für den Menschen.>
- **b)** <Möglichkeit>. <Folge.>

➡️ **Empfehlung: a.** <Grund in einem Satz.>
Wartet darauf: <Arbeit in Worten>. Alles andere läuft weiter.

---

❓ **2. …**
```

- **Titel**: verständlich ohne Vorwissen («Soll der Mindestpreis auch für Rabatte gelten?»),
  nicht nur eine Nummer.
- **Erklärung**: kein interner Jargon, keine Ticket-IDs, keine Dateinamen. Bei Regeln ein
  Beispiel mit Zahl: «abgemacht 300.00 → heute 337.80».
- **Möglichkeiten**: zwei bis vier vertretbare, je mit Folge. Keine Strohmänner.
- **Genau eine Empfehlung.** Ein «ja» nimmt sie an. «Ja zu allem» gilt für die ganze Runde,
  ausser für neue dauerhafte Prüfungen (Abschnitt 7).
- **Kaum umkehrbar?** Dann steht das in der Erklärung.

Über der Runde steht ein Satz: wie viele Fragen und wie man antwortet («1 a, 2 b», oder «ja»
für alle Empfehlungen).

## 4 Vor dem Bau, nicht danach – und nichts auf Vorrat

- Fachliche Auslegungen legst du am einfachsten Fall vor, **bevor** ein Worker baut.
- **Was von einer offenen Frage abhängt, wartet.** Es wird nicht vorläufig auf deiner
  Empfehlung gebaut. Alles, was nicht davon abhängt, läuft weiter; zieh Unabhängiges vor.
- Merkt ein Worker mitten im Bau, dass eine Regel fehlt, macht er fertig, was davon nicht
  abhängt, und meldet NEEDS_CONTEXT. Die Arbeit bleibt im Worktree liegen.
- Hat ein Worker eine fachliche Regel trotzdem selbst gesetzt, legst du sie als Frage vor: dass
  sie so gebaut ist und was eine Änderung kostet. Bis zur Antwort wird nicht gemergt, und kein
  Ticket baut darauf auf.

## 5 Entscheid-Log: `docs/fabrik-entscheide.md`

Die eine Quelle für alle Entscheide. Nummern werden nie wiederverwendet.

```
## Offen (kaum Umkehrbares zuerst, dann was am meisten freigibt)
E12 · Mindestpreis auch für Rabatte? · umkehrbar: kaum · gibt frei: T5, T6 · Empfehlung b · gefragt 14.03.
     hängt ab von: E11

## Ohne dich entschieden (noch nicht angesehen)
E13 · Hilfsmodul statt Klasse · Lead · umkehrbar: leicht · Ticket T4
     Weg zurück: ein Commit, keine Folgen für andere Tickets

## Entschieden
E11 · Rundung der Zwischensumme · Mensch, 13.03. · «b, aber erst am Schluss runden»
     Auslegung (Lead): kaufmännisch, 2 Stellen, nur im Total · Grund: Belege der Bank runden so
     Folgen: Totale alter Offerten ändern sich um höchstens 0.05 · Tickets T4, T7 · hängt ab von: –
E07 · überholt durch E11
```

- Die Antwort des Menschen steht **wörtlich**, deine Auslegung getrennt und als solche
  gekennzeichnet.
- **Folgen** und **hängt ab von** stehen bei jedem Entscheid, notfalls «keine».
- **Fällt oder ändert sich ein Entscheid**, gehst du alle durch, die direkt oder indirekt
  davon abhängen, und setzt sie auf «neu prüfen» (samt Tickets, auch gemergten). Betroffene
  Bahnen halten an. Dann Abgleich über alle Worktrees und eine Fragerunde zu dem, was neu
  offen ist.
- Auf einem Eintrag unter «Ohne dich entschieden» baut nur auf, was sich ebenso leicht ändern
  lässt. Wollte ein fachlicher oder kaum umkehrbarer Entscheid darauf aufbauen, legst du ihn
  zuerst vor.
- Ist eine Antwort mehrdeutig zuordenbar («1 a, 2 a» bei zwei Listen), fragst du in einem
  Satz nach, bevor ein Ticket auf einer Lesart startet.

## 6 Ohne dich entschieden

Der Mensch sieht im nächsten Bericht alles, was Agenten selbst gewählt haben und jemand
anders anders gewählt hätte: Einträge des Leads, «SELBST GESETZT» der Worker und
`SIGNAL … NICHT GEMELDET` von `wt-pruefen.sh`. Je Punkt eine Zeile: was, warum, **der
einfachste Weg zurück**.

Ein nicht gemeldetes Signal klärst du vor dem Merge: Verlangt das Ticket es, ist es in Ordnung.
Sonst ordnest du es nach Abschnitt 1 ein. Datenmigration und gelöschte oder übersprungene
Tests, die das Ticket nicht verlangt, sind immer eine Frage. Eine neue Abhängigkeit auch.

Widerspricht der Mensch nicht, gilt der Eintrag als angesehen und wandert nach «Entschieden»
mit dem Vermerk «Lead, gezeigt <Datum>», nicht als Antwort des Menschen.

## 7 Aus einem Fehler wird eine dauerhafte Prüfung – nur mit Bestätigung

Anlass: Ein Fehler ist trotz Abnahme in main gelandet, oder main wurde rot. Zuerst wird er
behoben. Kann **dieselbe Art** Fehler wieder vorkommen, schlägst du eine automatische Prüfung
vor, als Frage nach Abschnitt 3: welcher Fehler, was die Prüfung sucht, wo sie läuft, wie lange
sie dauert, was sie fälschlich melden könnte. Möglichkeiten sind mindestens «dauerhaft
einführen» und «nur diesen Fehler beheben».

- **Ohne ausdrückliches Ja zu genau dieser Prüfung wird sie nicht eingeführt**, auch nicht
  probeweise. Schweigen oder ein «ja zu allem» genügt nicht; frag dann einzeln nach. Der
  Regressionstest zum behobenen Fehler gehört zur Korrektur und braucht das nicht.
- Nach dem Ja ist sie ein eigenes Ticket. Nachweis: rot auf dem Stand mit dem Fehler, grün auf
  dem behobenen.
- Im Log steht sie als Entscheid des Menschen, mit dem Weg, sie wieder abzuschalten. Ein Nein
  steht auch dort, damit niemand nochmals fragt.
- Einmalige Fehler (Tippfehler, eine falsche Zahl) bekommen keine Prüfung.

## 8 Glossar: `GLOSSARY.md`

Nur Begriffe, die **geklärt werden mussten**, weil Mensch, Code oder Tickets sie verschieden
brauchten. Kein Vorrat, keine Technik, keine Regeln. Angelegt wird die Datei beim ersten
solchen Begriff; hat das Projekt schon ein Glossar, benutzt du jenes.

```
**Kunde**: wer die Rechnung bezahlt. Nicht: wer den Zugang benutzt (→ Benutzer).
```

Braucht der Mensch einen Begriff anders als Glossar oder Code, sprichst du es sofort an und
fragst nach Abschnitt 3. Danach trägst du die Klärung ein und ergänzt offene Tickets unter
BEGRIFFE. Nur du schreibst ins Glossar; Worker melden Unklarheiten.

## 9 Rückmeldung an den Menschen

Höchstens rund 15 Zeilen, eine Fragerunde nicht mitgezählt:

```
LIEGT BEI DIR: Fragerunde, Meilensteine zum Ansehen – oder «nichts»
GELANDET: was seit der letzten Meldung in main ist, und wie es geprüft wurde
OHNE DICH ENTSCHIEDEN: je eine Zeile mit dem Weg zurück – oder «nichts»
LÄUFT: Bahnen in je einer Zeile, und was wartet
```

Melde dich bei Entscheidbedarf, Meilenstein oder Problem, nicht bei jedem Zwischenschritt.
Gilt ein Entscheid dauerhaft für das Projekt, schlag vor, ihn in `CLAUDE.md` aufzunehmen.

Der Mensch kann jederzeit in eigenen Worten steuern: eine Bahn anhalten, vorziehen,
Spielraum enger oder weiter setzen, ein Ticket streichen, einen Entscheid ändern. Wirkung
sofort: laufende Worker der betroffenen Bahn bekommen einen Nachtrag oder werden
angehalten; Arbeit wird dabei nie verworfen, ohne zu fragen.
