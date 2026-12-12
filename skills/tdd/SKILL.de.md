# Jeweils ein Verhalten testen

Schreibe oder prüfe Tests mit beobachteten roten und grünen Läufen. Nutze den Skill bei verlangten Tests, Regressionen und Prüfungen der Testqualität.

1. Ermittle den vorhandenen Testbefehl und die Konventionen des Projekts. Wähle ein beobachtbares Verhalten am normalen Einstiegspunkt.
2. Schreibe einen Test und führe ihn vor der Änderung der Implementierung aus. Prüfe, dass die Assertion aus dem beabsichtigten Grund fehlschlägt und die Testumgebung funktioniert.
3. Implementiere das Verhalten, führe denselben Test und danach die relevanten vorhandenen Tests aus. Räume bei grünen Prüfungen auf.
4. Nenne eine konkrete falsche Implementierung, an der der Test scheitern würde. Prüfe bei einer gesperrten Aktion auch, dass die verbotene Änderung ausblieb.

Rufe Kommandozeilenwerkzeuge als Unterprozess auf und prüfe Exitcode, Ausgabe und relevante Nebenwirkungen. Ersetze Netzwerk- und Modellaufrufe durch lokale Testdaten. Teste Datenbankberechtigungen im lokalen Testschema mit der echten Zugriffspolicy und einer eingeschränkten Rolle. Lass zur Prüfung eines Wettlaufs die relevanten Vorgänge in getrennten Sitzungen überlappen und prüfe den resultierenden Zustand. Teste Edge Functions bei auth-abhängigem Verhalten mit fehlenden, ungültigen und berechtigten Identitäten am Handler. Verwende Testersatz für externe Dienste.

Methodische Quellen [Superpowers test-driven-development](https://github.com/obra/superpowers/tree/main/skills/test-driven-development), [tdd](https://github.com/mattpocock/skills).
