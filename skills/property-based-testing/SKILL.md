---
name: property-based-testing
description: Entwirf, prüfe oder korrigiere Eigenschaftstests über viele Eingaben für Beträge, Steuersätze, Fristen, Parser und Zahlenformate. Nutze bei vorhandenem TypeScript-Testsetup fast-check, um Regeln zu prüfen, Gegenbeispiele einzuordnen und leere oder tautologische Tests zu erkennen.
---

# Eigenschaftstests

Formuliere, welche Regel für den gesamten erlaubten Eingabebereich gelten soll. Lass den Generator nach einem Gegenbeispiel suchen. Wenn die Berechnung hinter Datenbankzugriffen oder anderer Ein- und Ausgabe steckt, prüfe zuerst, ob du die fachliche Regel über eine geeignete Schnittstelle beobachten kannst. Nutze einzelne Beispieltests, wenn keine allgemeine Eigenschaft vereinbart ist.

## Eigenschaften auswählen

| Eigenschaft | Formel | Wann sie passt |
|---|---|---|
| Hin-und-zurück (Roundtrip) | `decode(encode(x)) == x` | Serialisierung und Umwandlungen |
| Umkehrung | `f(g(x)) == x` | Verschlüsselung, Kompression |
| Orakel | `neu(x) == referenz(x)` | Optimierung mit unabhängiger Referenz |
| Idempotenz | `f(f(x)) == f(x)` | Normalisierung, Formatierung, Sortierung |
| Invariante | Gilt vor und nach der Operation | Transformationen und Zustandsübergänge |
| Leicht prüfbares Ergebnis | `is_sorted(sort(x))` | Algorithmen mit unabhängiger Ergebnisprüfung |
| Kommutativität | `f(a, b) == f(b, a)` | Symmetrische Operationen |
| Assoziativität | `f(f(a,b), c) == f(a, f(b,c))` | Kombination von Operationen |
| Neutrales Element | `f(x, e) == x` | Operationen mit neutralem Element |

Stärke der Eigenschaften, schwächste zuerst: `kein Absturz → Typ bleibt erhalten → Invariante → Idempotenz → Roundtrip / Orakel`.

Wähle die stärkste Eigenschaft, die der Vertrag trägt. „Kein Absturz“ allein rechtfertigt selten einen Eigenschaftstest. Findest du nur das, prüfe erst, ob eine kleine Umstellung des Codes etwas Stärkeres zugänglich macht (siehe [references/refactoring.md](references/refactoring.md)). Wenn nicht, ist die ehrliche Auskunft, dass dieser Code kein guter Kandidat ist und Beispieltests bekommt. Leite Grenzwerte aus der Spezifikation ab. Prüfe bei einem Roundtrip auch bekannte Ein- und Ausgaben, wenn beide Funktionen denselben Fehler teilen könnten.

## Leere Tests erkennen

- **Tautologie.** `assert add(a, b) == a + b` wiederholt die Implementierung; kein Fehler, den beide teilen, kann den Test brechen. Stelle die Produktionsrechnung im Test nicht einfach nach. Wähle eine unabhängige Erwartung oder Eigenschaft. Zwei Aufrufe mit identischer Eingabe können Determinismus prüfen, wenn sich ihre Ergebnisse tatsächlich unterscheiden könnten.
- **Unwirksamer Generator.** Prüfe, ob die relevanten Fälle bis zur Assertion gelangen. Zu enge Filter lassen wichtige Eingaben aus. Ein Filter (`assume()`, bei fast-check `fc.pre()` oder `.filter()`), der fast alles verwirft, lässt den Test grün laufen, ohne etwas zu prüfen. Widersprüchliche Annahmen können alle Eingaben verwerfen. Kodifiziere die Eingabebedingungen möglichst im Generator.
- **Verschluckter Fehler.** Fängt der Test jede Ausnahme ab, auch die der Assertion, kann er dadurch grün bleiben. Fange nur die für den Fall erwartete Ausnahme ab und lass andere Fehler den Test abbrechen.
- **Fehlende Assertion.** Prüfe, ob der Test eine beobachtete Ausgabe oder Zustandsänderung bewertet.

Führe den Test in einer Arbeitskopie mit einer gezielt falschen Implementierung aus. Bleibt er grün, schärfe die Eigenschaft oder den Generator.

## Passende Referenz öffnen

| Aufgabe | Datei |
|---|---|
| Neue Tests und Generatoren entwerfen | [references/generating.md](references/generating.md) |
| Berechnung für einen Test zugänglich machen | [references/refactoring.md](references/refactoring.md) |
| Bestehende Eigenschaftstests prüfen | [references/reviewing.md](references/reviewing.md) |
| Ein minimiertes Gegenbeispiel einordnen | [references/interpreting-failures.md](references/interpreting-failures.md) |
| Vorhandene Bibliothek erkennen | [references/libraries.md](references/libraries.md) |

Prüfe ein Gegenbeispiel am dokumentierten Verhalten. Nenne zuerst belegte Fehler und unklare Spezifikationen. Kennzeichne, was du nicht geprüft hast. Nutze die Bibliothek, die das Projekt bereits verwendet. Fehlt eine geeignete Bibliothek, nenne die zu prüfende Eigenschaft und welche Bibliothek sie abdecken würde.

Bearbeitung des Skills von Trail of Bits unter CC BY-SA 4.0. Herkunft und Änderungen stehen in [QUELLE.txt](QUELLE.txt).
