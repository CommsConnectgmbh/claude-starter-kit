# Erweitertes Setup

**Deutsch** · [English](README.md)

Die [Anleitung](../docs/11-advanced-setup.de.md) erklärt die optionalen Modellrollen, die Kontoeinrichtung und die Datengrenzen. Das [Starter-Kit](../README.de.md) funktioniert auch allein mit Claude Pro.

| Datei | Zweck |
|---|---|
| [Codex-Vorlagen](codex/) | GPT-6.2 Sol mit mittlerem Denkaufwand, Astra für schwierige Entscheidungen, Luna für Automationen |
| [Claude-Anweisungen](claude/CLAUDE.snippet.md) | Sonnet 5.5 verteilt Aufträge, Fable 5.2 plant und prüft, ein anderer Autor setzt um |
| [gemini-research](tools/gemini-research) | Öffentliche Recherche und Zusammenfassungen mit Quellen, mit Hydrogen oder für tiefe Fälle mit Neon |
| [gemini-code](tools/gemini-code) und [Antigravity-Hook](hooks/agy-guard.py) | Öffentliche Programmieraufträge mit Neon oder Carbon im verknüpften Worktree, mit Terminal-Sandbox und Git-Transportsperre |
| [Datenschutz-Hook](hooks/privacy-guard.py) | PreToolUse-Regeln für Claude Code und Codex |
| [Lokale Zusammenfassung](tools/lokal-zusammenfassen) | Lange Dokumente lokal mit Ollama aufbereiten und Tabellenzeilen per Skript zählen |

Der Code-Starter braucht Python ab 3.9, Git und die Antigravity CLI unter macOS oder Linux. Lass dieses Verzeichnis zusammen, damit beide Gemini-Werkzeuge die gemeinsamen Datenschutzprüfungen laden können. Richte den Hook gemäß [Programmier-Setup](../docs/11-advanced-setup.de.md#44-gemini-programmierung-im-verknüpften-worktree) ein und prüfe ihn.

Grenze des Hooks: Er prüft Befehle und Werkzeugpfade, nicht das Verhalten eines Skripts. Ein Test- oder Build-Skript, das Gemini ändert und ausführt, kann jede Datei lesen, die dein Benutzer lesen kann, sofern die Antigravity-Sandbox das nicht verhindert. Nutze `gemini-code` nur für öffentlichen Code und auf einem Rechner, auf dem dieses Risiko vertretbar ist.
