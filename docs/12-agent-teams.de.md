**Deutsch** · [English](12-agent-teams.md)

# Agententeams: wann mehr Agenten helfen und wann sie nur mehr kosten

Mehrere Agenten gleichzeitig zu starten ist einfach. Damit das Ergebnis besser oder schneller wird, braucht es ein paar Regeln. Diese Anleitung verbindet veröffentlichte Messwerte von Anthropic mit der Auswertung eines Monats eigener Sitzungen.

## Was Anthropic gemessen hat

Aus [Evidence from scaling agents at Anthropic](https://www.anthropic.com/institute/scaling-agents) (15. Dezember 2026):

- Menschen sprechen meist mit **einem Agenten, der ein Team koordiniert**.
- Im Oktober 2026 lag die **Tagesspitze** pro Person in den Forschungsteams im Median bei etwa 10 gleichzeitig arbeitenden Agenten. Das ist ein Spitzenwert, kein Dauerbetrieb.
- **Größere Teams sind vor allem schneller.** Mit genug Zeit können kleinere Teams am Ende gleichziehen. In einem Test erledigten viermal so viele Agenten die Arbeit etwa doppelt so schnell.
- **Ein besseres Modell kann ein größeres Team schlagen.** Bei einer Aufgabe machte ein einzelner Agent mit Opus 5.5 einen Trainingsschritt etwa 1,9-mal schneller. Vier Agenten mit Opus 5 erreichten etwa das 1,4-Fache.
- Etwa **ein Drittel der Ausgabe-Tokens** floss in die Prüfung eigener und fremder Arbeit.
- **Teams können in eigenen Abläufen versinken.** Ein Team bat einen anderen Agenten an einem einzigen Tag 61.435-mal um Erlaubnis.

Der Bericht beschreibt Aufgaben und Budgets von Anthropic. Er ist keine Einrichtungsanleitung, und die Teamgrößen lassen sich nicht auf ein Abo mit Nutzungsgrenzen übertragen.

## Was unsere eigenen Sitzungen gezeigt haben

Ein Setup, ein Monat, gemessen an lokalen Sitzungsmetadaten und bewertet mit API-Listenpreisen. Deine Werte werden abweichen.

- **Die Kontextgröße war der größte Kostenblock.** 49 % des Werts entfielen auf das Lesen von zwischengespeichertem Kontext, nur 18 % auf die Ausgabe.
- **Wenige langlebige Unteragenten dominierten.** Weniger als 5 % der Unteragenten kamen auf jeweils mehr als 200 Modellaufrufe. Sie verursachten 62 % aller Kosten für Unteragenten.
- **Unsere Regel hatte eine Lücke.** „Ab 200.000 Tokens frisch beginnen“ kam erst im Lauf des Monats dazu und nannte Unteragenten nicht. Ihre Wirkung haben wir nicht gemessen.

## Die Regeln

Die Zahlen sind von uns gewählte Startwerte. Passe sie nach eigenen Messungen an.

1. **Sprich mit einem Koordinator.** Er zerlegt die Arbeit, vergibt sie, führt die Ergebnisse zusammen und berichtet einmal.
2. **Setze ein Team nur für teilbare Arbeit ein.** Ab drei unabhängigen Teilen mit 3 bis 5 Agenten beginnen. Eng verzahnte Arbeit, kleine Aufträge und Rückfragen bleiben bei einem Agenten.
3. **Schreibe einen vollständigen Auftrag.** Ziel, Ort, eigene Dateien des Agenten, Grenzen, Abnahme und gewünschte Form der Antwort. Jeder Agent, der Code schreibt, bekommt einen eigenen Git-Worktree.
4. **Ein Auftrag je Agent, danach ist Schluss.** Gegen 200 Modellaufrufe oder 200.000 Tokens Kontext sichert der Agent Stand, Belege und nächsten Schritt. Ein frischer Agent macht weiter.
5. **Wähle das Modell bewusst.** Ein mittleres Modell für Routineaufgaben, ein stärkeres für Planung, schwere Probleme und Abnahme. Probiere erst ein stärkeres Modell, bevor du Agenten hinzufügst.
6. **Führt eine gemeinsame Aufgabenliste.** Aufgabe, Zuständiger, Stand, Beleg. Keine Statusrunden zwischen Agenten und keine selbst erfundenen Freigabeschritte.
7. **Prüfe gebündelt.** Ein unabhängiger Prüfer liefert alle Befunde auf einmal und prüft danach die Korrekturen. Wird dieselbe Änderung zweimal gesperrt, reiche sie nicht erneut ein, sondern überdenke ihren Zuschnitt.

## Endlose Prüfrunden vermeiden

Wir haben 386 sperrende Befunde aus unserem eigenen Freigabeverfahren eingeordnet. Die Einordnung stammt von einem einzelnen KI-Prüfer, die Anteile sind also Näherungen. Etwa 62 % nannten einen konkreten Fehler oder eine Lücke bei Daten, Anmeldung oder Zahlung. 19 % betrafen Tests, die nicht zur Änderung passten, weitere 19 % Ablauf, Unterlagen oder allgemeine Robustheit. Die Prüfer lagen meist richtig. Viele Wiederholungen entstanden durch die Art, wie Änderungen erneut eingereicht wurden.

**Bevor du erneut einreichst:**

- Behebe die ganze Fehlerklasse. Liste alle Zustände und Aufrufstellen mit demselben Verhalten auf und teste sie gemeinsam.
- Vereinfache, bevor du weitere Absicherungen einbaust. Automatisiere den eindeutigen Standardfall und gib alles andere in die manuelle Prüfung.
- Bringe die Änderung auf den aktuellen Hauptzweig und lass dann die Tests laufen. Reiche nichts mit rotem oder ausstehendem Check ein.
- Testattrappen müssen sich in allen für die Änderung wichtigen Punkten wie der echte Dienst verhalten, auch bei Triggern und Fehlerantworten.

**Sag dem Prüfer, was sperren darf:** ein konkreter Fehler, eine Lücke bei Daten, Anmeldung, Zahlung oder einem unumkehrbaren Schritt, oder ein Test, der die Änderung nicht belegt. Rote oder ausstehende Pflichtchecks sperren weiterhin. Alles andere ist ein Hinweis. Verlange für eine Sperre keine genaue Datei und Zeile. Fast keiner unserer Befunde nannte sie, auch nicht die schweren, die wir im Code bestätigt haben.

## Welche Arbeit lässt sich teilen?

| Gut teilbar | Bei einem Agenten lassen |
|---|---|
| Eine Fehlerart in getrennten Modulen suchen | Einen Fehler mit unbekannter Ursache eingrenzen |
| Testläufe mehrerer Apps | Ein Umbau, bei dem jede Datei von den anderen abhängt |
| Unabhängige Fragen recherchieren | Einen zusammenhängenden Text schreiben |
| Dieselbe kleine Änderung in mehreren Repos | Alles, was sich in einem Satz beschreiben lässt |

## Auftragsvorlage zum Kopieren

```text
Ziel: <ein überprüfbares Ergebnis>
Ort: <Repo, Worktree, Branch>
Deine Dateien: <Dateien oder Ordner, die sonst niemand bearbeitet>
Nicht anfassen: <Dateien, Dienste, fremde Sitzungen>
Daten: <öffentlich / intern / muss lokal bleiben>
Fertig, wenn: <Befehl und erwartetes Ergebnis>
Rückmeldung: Ergebnis, Beleg, offene Punkte. Höchstens 15 Zeilen.
Danach beenden. Wenn es länger dauert, zuerst Stand und nächsten Schritt sichern.
```

## Standardmodell für Unteragenten setzen

Ohne Vorgabe können Unteragenten das Modell der Hauptsitzung übernehmen. Diese Variable greift, wenn weder der einzelne Aufruf noch die Agentendefinition ein Modell nennt. In `~/.claude/settings.json`:

```json
{
  "env": {
    "CLAUDE_CODE_SUBAGENT_MODEL": "sonnet"
  }
}
```

Nenne ein stärkeres Modell ausdrücklich in den Aufträgen, die es brauchen. Eingebaute Agenten können sich anders verhalten, siehe [Dokumentation zu Unteragenten](https://code.claude.com/docs/en/sub-agents).

## Erst messen, dann mehr Agenten

Vergleiche dieselbe Art von Aufgabe mit einem Agenten und mit einem kleinen Team. Halte Laufzeit, Tokens, Zahl der Prüfrunden und das Bestehen der ersten Abnahme fest. Behalte das Team nur, wenn es bei einem Punkt gewinnt, der dir wichtig ist.

Sitzungsdateien können Kundendaten, Personendaten und Zugangsdaten enthalten. Werte sie lokal aus und entnimm nur Metadaten wie Modell, Tokenzahlen und Zeitstempel.
