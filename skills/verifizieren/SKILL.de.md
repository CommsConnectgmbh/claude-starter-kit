# Abgeschlossene Arbeit verifizieren

Prüfe Aussagen über erledigte Arbeit mit frischen Belegen. Nutze den Skill vor der Meldung einer Korrektur, bestandener Prüfungen, einer installierten Einstellung oder einer Live-Änderung.

1. Wähle zu jeder Behauptung eine passende Prüfung. Verwende den tatsächlichen Einstieg und die Zielumgebung. Eine Prüfung des Zustands kann den Zustand belegen, ohne seine Ursache zu zeigen.
2. Führe die Prüfung nach der letzten relevanten Änderung aus. Erfordert sie einen unzulässigen Schreibzugriff oder eine nicht erlaubte externe Aktion, halte den fehlenden Beleg fest.
3. Lies Exitstatus, Ausgabe und Prüfumfang. Prüfe, ob die relevanten Fälle tatsächlich ausgeführt wurden.
4. Berichte über die Behauptung, das geprüfte Ziel, den Befehl und das beobachtete Ergebnis. Nenne fehlgeschlagene, blockierte oder fehlende Prüfungen zuerst.

| Behauptung | Beleg |
|---|---|
| Tests sind grün | Der aktuelle relevante Testlauf samt Exitstatus |
| Ein Fehler ist behoben | Der ursprüngliche Ablauf und derselbe Regressionstest, der vor der Korrektur aus dem gemeldeten Grund fehlschlägt und danach besteht |
| Eine Änderung ist live | Das erwartete Verhalten am tatsächlichen Deployment-Ziel |
| Eine Einstellung oder Version ist installiert | Die wirksame Einstellung oder Version direkt am Ziel abgefragt |
| Delegierte Arbeit ist erledigt | Den Diff unabhängig mit dem Auftrag abgleichen und die relevanten Prüfungen ausführen |

Methodische Quelle [Superpowers verification-before-completion](https://github.com/obra/superpowers/tree/main/skills/verification-before-completion).
