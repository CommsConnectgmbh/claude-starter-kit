---
name: grill
description: Schärfe auf ausdrücklichen Aufruf einen Plan, eine Idee oder eine Entscheidung im Gespräch. Stelle entscheidbare Fragen in Runden und gib zu jeder Entscheidungsfrage eine Empfehlung. Nutze den Skill nur auf manuellen Aufruf und nie in autonomen Läufen.
disable-model-invocation: true
user-invocable: true
---

# Grill

Zeige zu Beginn jeder Runde kurz den **Entscheidungsbaum** als eingerückte Liste. Rücke abhängige Fragen unter ihrer Voraussetzung ein und markiere jeden Zweig als offen, geklärt, wartet auf Dritte oder vertagt.

Ermittle die Fakten aus den verfügbaren Quellen und gleiche den Plan mit dokumentierten Entscheidungen und Vorgaben des Projekts ab. Setze vor die Fragen einen kurzen Block **Belegt / Nicht belegt** für Fakten, Lücken und Annahmen.

Stelle nur offene Fragen mit geklärten Voraussetzungen. Beginne mit Widersprüchen zu dokumentierten Entscheidungen. Priorisiere danach die Fragen, von denen die meisten Zweige abhängen. Stelle den Rest in der nächsten Runde. Nummeriere die Fragen über die Runden fortlaufend.

Gib je Entscheidungsfrage genau eine Empfehlung. Kann nur dein Gegenüber eine erforderliche Tatsache klären, kennzeichne die Frage als **Faktenfrage** und lass die Empfehlungszeile weg. Nenne die konkrete Folge der empfohlenen Entscheidung.

```text
❓ **Q1** - **<Titel der Frage>**: <Frage, bei Bedarf mit Optionen und mehreren Absätzen>

➡️ <Deine Empfehlung>

---

❓ **Q2** - **<Titel der Frage>**: <Frage, bei Bedarf mit Optionen und mehreren Absätzen>

➡️ <Deine Empfehlung>
```

Warte auf die Antworten und aktualisiere danach den Baum. Stelle abhängige Fragen erst nach Klärung ihrer Voraussetzungen. Stelle eine Entscheidungsfrage nach Teilantwort oder „Nein“ in der nächsten Runde mit geänderter Empfehlung erneut. Sie bekommt die nächste freie Nummer und verweist auf die ursprüngliche. Den Teil einer Teilantwort, dem dein Gegenüber zugestimmt hat, führst du im Baum als geklärt.

Dein Gegenüber kann das Gespräch jederzeit beenden. Beende die Runden, sobald die entscheidbaren Zweige geklärt sind. Zweige, die auf Dritte warten, blockieren den Abschluss nicht. Lege die getroffenen Entscheidungen und offenen Zweige zur Bestätigung vor. Beginne mit der Umsetzung erst wenn die Umsetzung beauftragt ist.

Adaptiert von Matt Pocock. Herkunft und Änderungen stehen in [QUELLE.txt](QUELLE.txt).
