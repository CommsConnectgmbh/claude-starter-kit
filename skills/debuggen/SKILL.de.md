# Einen konkreten Fehler untersuchen

Reproduziere einen konkreten Softwarefehler oder eine Leistungsregression, miss die Ursache und prüfe die Korrektur per Regressionstest.

1. Baue eine wiederholbare Prüfung, die beim gemeldeten Symptom fehlschlägt. Halte Eingabe, Umgebung sowie erwartetes und beobachtetes Verhalten fest. Warte bei asynchronem Verhalten auf die relevante Bedingung. Kannst du den Fehler nicht reproduzieren, nenne die Versuche und die fehlende Beobachtung.
2. Entferne schrittweise Eingaben, Schritte und Abhängigkeiten, bis eine kleine Reproduktion übrig ist.
3. Ist die Ursache noch offen, sortiere plausible Hypothesen nach Beleglage. Bestimme je Hypothese eine Beobachtung, die sie von den anderen unterscheidet. Ändere pro Prüfung eine Variable.
4. Miss Eingaben und Ausgaben an den relevanten Systemgrenzen. Finde die erste unerwartete Beobachtung. Schwärze Geheimnisse vor dem Speichern oder Weitergeben von Logs.
5. Behebe die bestätigte Ursache. Wiederhole denselben Regressionstest und den ursprünglichen Ablauf mit repräsentativen Eingaben. Entferne vorübergehende Diagnosepunkte und berichte über verbleibende Prüflücken.

Methodische Quellen [Superpowers systematic-debugging](https://github.com/obra/superpowers/tree/main/skills/systematic-debugging), [diagnosing-bugs](https://github.com/mattpocock/skills).
