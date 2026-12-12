**Deutsch** · [English](11-advanced-setup.md)

# Erweitertes Setup für Claude Code, Codex, Gemini und lokale Werkzeuge

Modellkonfiguration vom **12. Dezember 2026**. Beginne mit einem Werkzeug und ergänze die anderen nach Bedarf. Das Starter-Kit funktioniert auch allein mit Claude Pro.

## 1. Rollen verteilen

| Rolle | Modell oder Werkzeug | Aufgabe |
|---|---|---|
| Verteiler | Claude Sonnet 5.5 | Nimmt den Auftrag an, formuliert ihn für die Übergabe und leitet ihn weiter. |
| Planung und Abnahme | Claude Fable 5.2 | Plant schwierige Änderungen, prüft die Umsetzung und gleicht die Belege mit dem Auftrag ab. |
| Umsetzung | Gemini 4 Neon, bei großen Umbauten Gemini 4 Carbon | Bearbeitet öffentlichen Code über den abgesicherten Starter und führt lokale Prüfungen aus. |
| Texte und Gegencheck | Codex mit `gpt-6.2-sol`, mittlerer Denkaufwand | Schreibt Texte und Mailentwürfe, arbeitet im Browser, prüft Ergebnisse und programmiert, wenn Gemini nicht verfügbar oder die Aufgabe ungeeignet ist. `gpt-6.2-astra` bleibt schwierigen Entscheidungen vorbehalten. `gpt-6-luna` dient der Automation. |
| Recherche | `gemini-research` | `gemini-4-hydrogen-high` als Standard, `gemini-4-neon-high` für tiefe öffentliche Recherche. |
| Lokale Vorarbeit | Ollama und docling | Wandelt Dokumente um und verdichtet sie lokal. Beträge und Termine am Original prüfen, Zeilen per Skript zählen. |

Autor und Prüfer müssen verschieden sein. Fable kann Code von Gemini abnehmen. Lass Codex einen Plan gegenprüfen, den Fable geschrieben hat. Wenn Codex den Code schreibt, gib den Diff an einen unabhängigen Prüfer, der die Daten sehen darf. Zur Abnahme gehören die Prüfkriterien, relevante Testausgaben und Prüflücken. [OpenAI-Modellankündigung](https://openai.com/index/introducing-gpt-6-2-astra-sol/), [Anthropic-Modellankündigung](https://www.anthropic.com/claude-fable-and-mythos-5-2), [Antigravity-Modelle](https://antigravity.google/docs/models/).

**Allein mit Claude Pro** zerlegst du einen öffentlichen Auftrag mit Sonnet in einen Plan und eine Umsetzungsaufgabe. Setze sie in einer separaten Sitzung um. Gib den Diff einer zweiten Person oder einem anderen verfügbaren Modell zur Abnahme, das die Änderung nicht geschrieben hat. Fable benötigt im Pro-Tarif Nutzungsguthaben. Der Ablauf funktioniert mit den im Tarif enthaltenen Modellen. [Claude-Tarife und Preise](https://claude.com/pricing), [Fable-Nutzung je Tarif](https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan).

## 2. Preise und Kontingente vergleichen

Die Tabelle nennt öffentlich belegte Listenpreise in US-Dollar. Prüfe vor dem Abschluss den regionalen Preis im Checkout und das Kontingent in der Nutzungsanzeige des Kontos.

| Tarif | Veröffentlichter Preis | Kontingent |
|---|---|---|
| ChatGPT Business Standard | 25 US-Dollar je Platz bei monatlicher Zahlung oder 20 US-Dollar pro Monat bei jährlicher Zahlung | Work und Codex teilen sich das Kontingent. Der Verbrauch hängt von der Aufgabe ab. Veröffentlichte Nachrichtenspannen sind Schätzungen für bestimmte Modelle. [Abrechnung](https://help.openai.com/en/articles/8792536-managing-billing-and-seats-in-chatgpt-business), [Nutzung](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex). |
| ChatGPT Business Premium | 125 US-Dollar je Platz bei monatlicher Zahlung oder 100 US-Dollar pro Monat bei jährlicher Zahlung | Höheres Kontingent für Work und Codex, ohne Fünf-Stunden-Limit. [Abrechnung](https://help.openai.com/en/articles/8792536-managing-billing-and-seats-in-chatgpt-business). |
| Claude Pro | 20 US-Dollar bei monatlicher Zahlung oder 200 US-Dollar bei jährlicher Zahlung | Enthält Claude Code. Fünf-Stunden- und Wochenlimits gelten modellübergreifend. Fable benötigt Nutzungsguthaben. [Preise](https://claude.com/pricing), [Pro-Nutzung](https://support.claude.com/en/articles/8325606-what-is-the-pro-plan). |
| Claude Max / Ultra | 100 / 200 US-Dollar monatlich | Max enthält das Fünffache der Pro-Nutzung. Für Ultra nennt Anthropic das Zehnfache des Pro-Wochenkontingents und für verifizierte Konten kein Fünf-Stunden-Limit. Fable ist bis zur Hälfte des jeweiligen Wochenkontingents enthalten. [Preise](https://claude.com/pricing). |
| Claude Team | Standard 25 bzw. 20 US-Dollar je Platz und Monat bei monatlicher bzw. jährlicher Zahlung. Premium 125 bzw. 100 US-Dollar. | Premium enthält ein höheres Kontingent. [Preise](https://claude.com/pricing). |
| Google AI Pro | Siehe regionalen Checkout | Der bezahlte Pro-Tarif enthält Hydrogen, Neon und Carbon. Google nennt Fünf-Stunden-Intervalle und ein Wochenlimit. Zusätzliches KI-Guthaben ist optional. [Google-One-Tarife](https://one.google.com/intl/de_de/about/google-ai-plans/), [Antigravity-Tarife](https://antigravity.google/pricing), [Modelle](https://antigravity.google/docs/models/). |

Für reguläre neue ChatGPT-Business-Abos nennen die aktuellen Anmelde- und Abrechnungsseiten von OpenAI mindestens einen bezahlten Standard- oder Premium-Platz. [Anmeldung](https://help.openai.com/en/articles/8980713-sign-up-for-chatgpt-business).

<details>
<summary>Euro-Vergleich vom Oktober 2026</summary>

Historische Angaben vom 3. Oktober 2026. Die aktuellen US-Dollar-Preise stehen oben. Aktuelle Euro-Preise findest du im regionalen Checkout.

Die Kosten hängen vor allem davon ab, welche Codex-Plätze du wählst und wie viel du mit Claude arbeitest. **Zuerst zu den Codex-Plätzen:** ChatGPT Business braucht mindestens 2 Plätze. Es gibt zwei Arten:

| Platz | Preis | Codex-Kontingent pro 5 Stunden (laut OpenAI) |
|---|---|---|
| Standard | 21 € jährlich / 26 € monatlich | wie Plus: GPT-6 Astra 5–45, GPT-6 Sol 15–150, GPT-6 Luna 350–3.000 Nachrichten |
| Business 100 US-$ | 100 US-$ (Euro-Preis auf der Seite nicht angegeben) | GPT-6 Astra voll im Kontingent enthalten, Kontingent wie Pro 5x: Astra 25–225, Sol 70–700, Luna 1.750–14.000 |

Wenn du das Kontingent aufbrauchst, kaufst du zusätzliche Credits. Für Codex als Basis über den ganzen Arbeitstag ist hier ein 100-US-$-Platz plus ein Standard-Platz vorgesehen. Das ergab bei uns rund **130 € im Monat**. Quelle: [chatgpt.com/codex/pricing](https://chatgpt.com/de-DE/codex/pricing/?type=team).

Damit ergeben sich die folgenden Kombinationen. Den Rechenweg zu den Kosten findest du in der Fußnote.[^rechenweg]

| | Einstieg: Codex-Basis klein | Empfohlen: Codex-Basis voll | Mit größerem Gehirn | Alles bei Claude |
|---|---|---|---|---|
| Zusammensetzung | 2 Standard-Plätze + Claude Pro + Google AI Pro + Ollama | 100-$-Platz + Standard-Platz + Claude Pro + Google AI Pro + Ollama | wie „voll“, aber Claude Max 5x | Claude Max 20x |
| Netto pro Monat | **88,48 €** (jährlich 75,48 €) + Credits bei Bedarf | **rund 166 €** (130 € + 18 € + 18,48 €) | **rund 238 €** | **180 €** |
| Codex-Kontingent | wie Plus | wie Pro 5x, Astra inklusive | wie Pro 5x | keines |
| Claude-Kontingent | Pro | Pro | Max 5x | Max 20x |
| AVV für Kundendaten | Codex | Codex | Codex | **keiner** |

Soll auch Claude Kundendaten sehen, kommt zum Vergleich Claude Team hinzu. Für Claude Team besteht ein AVV. Mit 1 Premium- + 1 Standard-Platz kostet es 126,27 € monatlich bzw. 108 € jährlich. Zusammen mit 2 Standard-Codex-Plätzen und Google AI Pro sind das 196,75 € monatlich bzw. 168,48 € jährlich.

[^rechenweg]: Rechenweg: Ein Standard-Platz kostet 26 € monatlich / 21 € jährlich. Die 130 € stammen aus der realen Rechnung für 1 Business-100-$-Platz + 1 Standard-Platz. Claude Pro: 18/15 €; Max 5x: 90 €; Max 20x: 180 € (200 US-$, Euro-Preis aus dem Verhältnis 100/200 $ zu 90 €). Google AI Pro: 21,99 € brutto = 18,48 € netto. Claude Team Premium: 105,23/90 €, Standard: 21,04/18 €. Die Rechnung für die größere Kombination lautet: 238 € = 130 + 90 + 18,48.

Quellen (Stand 03.10.2026): [claude.com/pricing](https://claude.com/pricing), [chatgpt.com/pricing](https://chatgpt.com/pricing), [one.google.com](https://one.google.com). Preise ändern sich. Prüfe sie vor dem Abschluss selbst.

</details>

## 3. Kunden- und Personendaten im zugelassenen Workspace halten

Kunden- und Personendaten gehören in kein Verbraucher-Abo, auch nicht in Claude Pro oder Max. Verwende dafür einen zugelassenen Business-Workspace mit AVV oder verarbeite die Daten lokal.

| Dienst | Datenregel für dieses Setup |
|---|---|
| ChatGPT Business | Verwende einen zugelassenen Workspace mit Auftragsverarbeitungsvertrag (AVV). OpenAI nutzt Geschäftsdaten standardmäßig nicht zum Training. [Datenschutz für Unternehmen](https://openai.com/enterprise-privacy/), [AVV](https://openai.com/policies/data-processing-addendum/). |
| Private ChatGPT-Tarife und Claude Pro/Max/Ultra | Nur öffentliche oder anderweitig unbedenkliche Aufgaben. Prüfe die Einstellungen zur Modellverbesserung. [OpenAI-Dateneinstellungen](https://help.openai.com/en/articles/7730893-data-controls-faq), [Claude-Datenschutzeinstellungen](https://privacy.claude.com/en/articles/10301952-updates-to-our-privacy-policy). |
| Claude Team | Die Geschäftsbedingungen enthalten einen AVV. Prüfe die Freigabe der Organisation und das tatsächliche Konto, bevor du Kundendaten verarbeitest. [AVV](https://privacy.claude.com/en/articles/7996862-how-do-i-view-and-sign-your-data-processing-addendum-dpa), [Trainingsrichtlinie](https://privacy.claude.com/en/articles/7996885-how-do-you-use-personal-data-in-model-training). |
| Gemini / Antigravity | Nur öffentliche Aufträge und Eingaben. Kunden- oder Personendaten gehen nie an Gemini, auch nicht in Prompts, Workspace-Dateien, Testdaten oder Logs. Prüfe die Telemetrie-Einstellungen im Produkt. [Antigravity-Einstellungen](https://antigravity.google/docs/settings/). |
| Ollama auf deinem Rechner | Verwende ein heruntergeladenes lokales Modell und lokale Dokumentverarbeitung. [Ollama-Download und lokale Modelle](https://ollama.com/download). |

## 4. Werkzeuge einrichten

### 4.1 Codex

Installiere [Codex](https://developers.openai.com/codex/cli/) und melde dich an. Wähle für zugelassene Kundenarbeit den Business-Workspace. Ergänze die [Standardkonfiguration](../advanced/codex/config.toml.example) in `~/.codex/config.toml` und kopiere das [Astra-Profil](../advanced/codex/astra.config.toml) und das [Luna-Profil](../advanced/codex/luna.config.toml) nach `~/.codex/`. Ergänze die [Arbeitsanweisung](../advanced/codex/AGENTS.example.md) in `~/.codex/AGENTS.md`. Führe `codex exec "Antworte mit ok"` und `codex exec -p astra "Antworte mit ok"` aus. Prüfe das jeweils gemeldete Modell. [Modellzugang für Business und CLI-Voraussetzungen](https://help.openai.com/en/articles/12003714-chatgpt-business-models-and-limits).

### 4.2 Claude Code

Installiere [Claude Code](https://code.claude.com/docs/en/setup), melde dich mit Claude Pro an und schalte die Modellverbesserung unter Settings → Privacy aus, falls sie aktiv ist. Ergänze die [Anweisungen zur Arbeitsteilung](../advanced/claude/CLAUDE.snippet.md) in `~/.claude/CLAUDE.md`. Unter `/model` siehst du die verfügbaren Modelle. Richte bei verbundenen Werkzeugen den Datenschutz-Hook aus Abschnitt 5 ein.

### 4.3 Mit Gemini recherchieren

Installiere die [Antigravity CLI](https://antigravity.google/docs/cli/), starte `agy` und melde dich an. Mit `agy models` prüfst du die verfügbaren Modelle. Schalte in den CLI-Einstellungen **Enable Telemetry** aus. Lass das [Verzeichnis advanced](../advanced/README.de.md) zusammen und nimm den Unterordner `tools` in deinen PATH auf. Alternativ kannst du die Werkzeuge direkt über ihren Pfad starten.

```bash
./advanced/tools/gemini-research "Finde die aktuelle stabile Python-Version und ihre Release Notes"
./advanced/tools/gemini-research -m gemini-4-neon-high "Vergleiche die veröffentlichten Python-Releasepläne"
```

Mit `-C` kopiert das Werkzeug kleine UTF-8-Dateien aus einem ausdrücklich ausgewählten öffentlichen Verzeichnis in einen temporären Workspace. Symlinks, Binärdateien und Dateien mit Treffern in der Datenschutzprüfung überspringt es. Prüfe das Quellverzeichnis selbst. Die Prüfungen erkennen nicht jeden Namen, jede Vertragskondition und jedes Secret. Enthält das Ergebnis einen erkannten Identifikator oder ein Secret, hält das Werkzeug es von stdout zurück. Vollständige Antworten und Diagnoseausgaben speichert es standardmäßig in privaten Dateien unter `~/.local/state/gemini-research`.

### 4.4 Gemini-Programmierung im verknüpften Worktree

Der enthaltene Starter unterstützt **macOS und Linux**. Er benötigt Python ab 3.9, Git und eine Antigravity CLI mit Terminal-Sandbox und globalen Hooks. Halte das Starter-Kit außerhalb des Ziel-Worktrees. Verwende ein vertrauenswürdiges öffentliches Repository. Prüfe vor dem Start auch ignorierte Dateien, Arbeitsanweisungen und lokale Build-Skripte. Verwende eine Antigravity-Konfiguration ohne nicht vertrauenswürdige Hooks, Plug-ins oder zusätzliche Datei- und Netzwerkfreigaben.

1. Führe `./advanced/tools/gemini-code --hook-config` aus. Ergänze die ausgegebene Gruppe in `~/.gemini/config/hooks.json` und behalte andere Einträge bei. Prüfe aus einem eigens dafür angelegten öffentlichen Worktree mit `/hooks` in Antigravity, ob die Gruppe aktiv ist. Verwende für den Starter dasselbe Python und denselben Pfad zum Kit. [Antigravity-Hook-Registrierung](https://antigravity.google/docs/hooks/?tab=cli).
2. Lege im Ziel-Repository mit `git worktree add -b task/public-example ../example-worktree` einen verknüpften Worktree an. Wechsle zurück ins Starter-Kit und rufe den Starter mit `-C` und der Wurzel des Worktrees auf. Nutze `-m carbon` nur bei einem größeren Umbau.
3. Lies als Prüfer den Diff und führe die Prüfungen aus. Lass dir zu gemeldeten Testergebnissen die tatsächliche Prüfausgabe geben.

```bash
./advanced/tools/gemini-code -C /path/to/example-worktree "Ergänze ein öffentliches Beispiel und führe seine lokalen Tests aus"
```

Der Starter weist Haupt-Checkouts sowie sensible Aufträge oder Repository-Pfade ab. Er prüft den registrierten Hook mit erlaubten und gesperrten Aufrufen und aktiviert die Terminal-Sandbox. Der Hook beschränkt Werkzeugaufrufe auf lokale Workspace-Operationen und sperrt Sandbox-Umgehung, direkte Commits, Pushes, Deploys, Paketveröffentlichungen und andere Agenten. Der Starter filtert geerbte Zugangsdaten aus der Umgebung und sperrt alle Git-Transporte in Git-Kindprozessen, auch bei einem Push aus einem Build-Skript. Die Schutzmaßnahmen setzen vertrauenswürdigen lokalen Code und passende Einstellungen voraus. Der Hook kann nicht alles prüfen, was innerhalb eines Testskripts läuft. Die Git-Transportsperre gilt für Kindprozesse, die ihre Umgebung erben. [Terminal-Sandbox](https://antigravity.google/docs/sandbox/?tab=cli), [Berechtigungen im Headless-Modus](https://antigravity.google/docs/cli/headless/).

Führe die Tests ohne Abo mit `python3 -B -m unittest discover -s advanced/tests` aus. Sie verwenden ein Ersatzprogramm für `agy` und ein echtes lokales Git-Remote für die Push-Sperre. Prüfe nach einem Antigravity-Upgrade in einem eigens dafür angelegten öffentlichen Worktree die Sperre eines harmlosen Git-Konfigurationsbefehls sowie eine öffentliche Dateibearbeitung und einen lokalen Test.

### 4.5 Ollama und docling

Installiere [Ollama](https://ollama.com/download) und lade ein lokales Modell mit `ollama pull gemma4:12b`. Installiere docling mit `uv tool install docling` oder `pip install docling`. Wandle ein Dokument mit `docling document.pdf --to md` um. Erstelle mit [lokal-zusammenfassen](../advanced/tools/lokal-zusammenfassen) eine kurze lokale Zusammenfassung. Installiere für Excel-Dateien `openpyxl` und teste `lokal-zusammenfassen --nur-text example.csv`.

## 5. Datenschutzprüfungen in die Steuerungswerkzeuge einbinden

Kopiere [privacy-guard.py](../advanced/hooks/privacy-guard.py) in das Hook-Verzeichnis des jeweiligen Werkzeugs. Der Hook prüft erkannte Gemini-Aufrufe auf Identifikatoren und Kundenpfade. Der Modus `--brain` sperrt für Claude zusätzlich Konnektoren mit Kundendaten und Kundenverzeichnisse. Ergänze den jeweiligen Eintrag bei deinen bestehenden Hooks.

**Claude Code** in `~/.claude/settings.json`:

```json
{ "hooks": { "PreToolUse": [ { "matcher": "*", "hooks": [
  { "type": "command", "timeout": 15, "command": "python3 ~/.claude/hooks/privacy-guard.py --brain" } ] } ] } }
```

**Codex** in `~/.codex/hooks.json`:

```json
{ "hooks": { "PreToolUse": [ { "matcher": "*", "hooks": [
  { "type": "command", "timeout": 15, "command": "python3 ~/.codex/hooks/privacy-guard.py" } ] } ] } }
```

Beachte die Anleitung der jeweiligen CLI für vertrauenswürdige Hooks. Prüfe den Hook mit synthetischen Daten, bevor du dich darauf verlässt. Halte Aufträge und Workspaces für Gemini auch bei aktivem Hook öffentlich.

## 6. Kontext kurz halten

Verwende mittleren Denkaufwand für die tägliche Arbeit mit Codex. Astra bleibt schwierigen Entscheidungen vorbehalten. Lass Nachrichten zuerst auflisten und öffne nur die nötigen. Halte jede Sitzung bei einem Thema. Wandle lange Dokumente in Text um und verdichte ihn lokal. Ermittle Anzahlen und Summen per Skript und prüfe Termine und Beträge an der Quelle.
