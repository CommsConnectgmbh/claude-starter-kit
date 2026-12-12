---
name: web-design-guidelines
description: >-
  Prüfe UI-Code mechanisch gegen feste lokale Regeln für Barrierefreiheit, Fokus, Formulare, Animation, Touch und Navigation. Verwende den Skill bei gezielten Prüfungen von UI-Code. Melde bestätigte Befunde als Datei:Zeile. Nicht zum Gestalten, für Entwürfe oder für reine Backend-Änderungen.
metadata:
  author: vercel
  version: "1.1.0"
  argument-hint: <file-or-pattern>
---

# Web Interface Guidelines

1. Lies vor jeder Prüfung die gebündelten Regeln in [references/command.md](references/command.md). Verwende den lokalen Stand.
2. Setze die angegebenen Dateien oder das Dateimuster für den Platzhalter in der Regeldatei ein. Ohne ausdrückliche Dateiauswahl prüfe die UI-Dateien, die der Auftrag betrifft. Frage nach den Dateien, wenn der Prüfumfang aus dem Auftrag und den vorliegenden Änderungen nicht hervorgeht.
3. Prüfe die Dateien gegen die jeweils anwendbaren Regeln. Beurteile Schreibweisen und Beispieltexte nach der Sprache der Oberfläche und den Projektvorgaben.
4. Gib bestätigte Befunde knapp und nach Datei gruppiert im Format `Datei:Zeile` aus. Nenne zuerst die gravierendsten bestätigten Mängel und kennzeichne ungeprüfte Punkte. Folge dem Ausgabeformat in der Referenz. Führe Befunde ohne Grundlage in der Regeldatei getrennt unter „Außerhalb der Regeldatei“ auf.

Adaptiert von Vercel Labs. Herkunft und Änderungen stehen in [QUELLE.txt](QUELLE.txt).
