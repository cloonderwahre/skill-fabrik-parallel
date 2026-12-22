# Entscheide: vorlegen, festhalten, weiterarbeiten

Der Mensch steuert, die Agenten führen aus. Er entscheidet zwischen anderen Arbeiten.
Jede Frage muss für sich allein verständlich sein und sich mit einem Buchstaben
beantworten lassen.

## 1 Wer entscheidet

| Art | Beispiele | Wer |
|---|---|---|
| Fachlich | Rechenregel, Rundung, was der Benutzer sieht, Bedeutung eines Feldes | Mensch |
| Unumkehrbar oder heikel | Datenmigration, Löschen, Tabu-Domäne, Sicherheit, neue Kosten, Veröffentlichung | Mensch |
| Umfang | Ticket streichen oder erweitern, Arbeit verwerfen, Abbruch | Mensch |
| Technisch, umkehrbar, von aussen unsichtbar | Aufbau eines Moduls, Hilfsfunktion, Testaufteilung | Lead; Eintrag im Entscheid-Log |
| Innerhalb des Spielraums | siehe `tickets.md` | Worker; meldet «SELBST GESETZT» |

Im Zweifel eine Zeile höher einordnen. Technisch ist ein Entscheid nur, wenn der Mensch
ihn später ohne Datenverlust und ohne Umbau anderer Tickets ändern kann.

## 2 Form einer Frage

1. **Eindeutiger Name**, nicht nur eine Nummer («Mindestpreis neben dem Gesamtpreis»).
2. **Erklärung in normaler Sprache**, zwei bis vier Sätze: Was ist heute, warum stellt
   sich die Frage. Kein interner Jargon.
3. **Ein konkretes Beispiel am einfachsten Fall**, bei Regeln mit Zahl: «abgemacht
   300.00 → heute 337.80».
4. **Mindestens drei vertretbare Möglichkeiten** a / b / c, je mit Folge und Zahl.
   Keine Strohmänner. Gibt es wirklich nur zwei, sag das.
5. **Genau eine Empfehlung**, in einem Satz begründet.
6. **Was wartet**: welche Bahn steht, was läuft weiter, was eine spätere Änderung kostet.

Am Ende der Nachricht steht noch einmal in einem eigenen Absatz, was zu beantworten ist.

Höchstens vier Fragen je Paket, zuerst jene, die andere erübrigen oder am meisten
blockieren. Nichts fragen, was schon entschieden ist: zuerst im Entscheid-Log suchen
lassen.

## 3 Vor dem Bau, nicht danach

Fachliche Auslegungen legst du am einfachsten Fall vor, **bevor** ein Worker baut. Findet
erst der Prüfer die Auslegung, hast du einen Worker und eine Abnahme bezahlt und fragst
trotzdem. Setzt ein Worker eine fachliche Regel selbst, ist das kein Entscheid: Du legst
sie vor, mit dem Hinweis, dass sie so gebaut ist und was eine Änderung kostet. Bis zur
Antwort wird sie nicht gemergt.

## 4 Weiterarbeiten, während eine Frage offen ist

- Eine offene Frage blockiert nur die Bahn, die von ihr abhängt.
- Ist die Empfehlung leicht umzubauen und hat die Bahn Spielraum «normal» oder «frei»,
  darf sie **vorläufig** auf der Empfehlung weiterbauen. Im Ticket steht dann
  «vorläufig, Entscheid E… offen». **Gemergt wird erst nach der Antwort.**
- Unumkehrbares und Tabus warten immer.

## 5 Entscheid-Log: `docs/fabrik-entscheide.md`

Die eine Quelle für alle Entscheide. Offenes steht oben, geordnet danach, was am meisten
blockiert. Nummern werden nie wiederverwendet.

```
## Offen
E12 · Mindestpreis neben dem Gesamtpreis · blockiert Bahn A · gefragt 14.03. · Empfehlung b

## Entschieden
E11 · Rundung der Zwischensumme · Mensch, 13.03. · «b, aber erst am Schluss runden»
     Auslegung (Lead): kaufmännisch, 2 Stellen, nur im Total · Tickets T4, T7
E10 · Hilfsmodul statt Klasse · Lead (technisch, umkehrbar) · Ticket T4
E07 · überholt durch E11
```

- Die Antwort des Menschen steht **wörtlich**, deine Auslegung getrennt und als solche
  gekennzeichnet.
- Ein neuer Entscheid, der einem alten widerspricht, macht ihn «überholt». Danach
  Abgleich über alle offenen Worktrees.
- Ist eine Antwort mehrdeutig zuordenbar («1 a, 2 a» bei zwei Listen), fragst du in einem
  Satz nach, bevor ein Ticket auf einer Lesart startet.
- Gilt ein Entscheid dauerhaft für das Projekt, schlag vor, ihn in `CLAUDE.md`
  aufzunehmen. Dann gilt er auch ausserhalb der Fabrik.

## 6 Rückmeldung an den Menschen

Jede Rückmeldung hat dieselben drei Teile, höchstens rund 15 Zeilen:

```
LIEGT BEI DIR: Entscheide mit Namen, Meilensteine zum Ansehen – oder «nichts»
GELANDET: was seit der letzten Meldung in main ist, und wie es geprüft wurde
LÄUFT: Bahnen in je einer Zeile; vom Lead selbst Entschiedenes in einer Zeile
```

Melde dich bei Entscheidbedarf, Meilenstein oder Problem, nicht bei jedem Zwischenschritt.

Der Mensch kann jederzeit in eigenen Worten steuern: eine Bahn anhalten, vorziehen,
Spielraum enger oder weiter setzen, ein Ticket streichen, einen Entscheid ändern. Wirkung
sofort: laufende Worker der betroffenen Bahn bekommen einen Nachtrag oder werden
angehalten; Arbeit wird dabei nie verworfen, ohne zu fragen.
