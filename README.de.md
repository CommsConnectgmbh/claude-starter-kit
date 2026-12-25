**Deutsch** · [English](README.md)

# claude-starter-kit

**Skills, Agents, CLAUDE.md-Vorlagen und ein 10-Minuten-Setup für Claude Code — auf Deutsch.**

Das ist das Fundament, mit dem ein einzelner Gründer neben seinem Hauptjob 12 echte Apps gebaut hat — als öffentliches Starter-Kit verpackt. Für alle, die [Claude Code](https://docs.claude.com/en/docs/claude-code) frisch installiert haben und ein gutes Setup wollen, ohne sich durch die Doku zu wühlen.

*A German-language starter kit for Claude Code: skills, agents, CLAUDE.md templates, and a 10-minute setup — the foundation one founder used to ship 12 real apps alongside a day job.*

[![CI](https://github.com/CommsConnectgmbh/claude-starter-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/CommsConnectgmbh/claude-starter-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/CommsConnectgmbh/claude-starter-kit?style=social)](https://github.com/CommsConnectgmbh/claude-starter-kit/stargazers)

![/council in Aktion — Claude spielt fünf Perspektiven auf eine Entscheidung durch und gibt eine klare Empfehlung](assets/council-demo.gif)

*Einer der enthaltenen Skills: `/council` spielt fünf Perspektiven auf eine Entscheidung durch und gibt eine klare Empfehlung — echte Aufnahme.*

---

**Du hast gerade [Claude Code](https://docs.claude.com/en/docs/claude-code) installiert. Was jetzt?**

Mach diese drei Sachen und du hast ein gutes Setup. Zehn Minuten.

---

## 1. Eine CLAUDE.md in dein Projekt legen

`CLAUDE.md` ist eine kleine Datei im Wurzelverzeichnis deines Projekts. Claude liest sie bei jeder Anfrage automatisch. Da rein gehört: was das Projekt ist, welche Befehle es gibt (`npm run dev`, `pytest`, etc.), und was Claude NICHT tun soll.

```bash
git clone https://github.com/CommsConnectgmbh/claude-starter-kit.git
cd dein-projekt
cp ../claude-starter-kit/templates/CLAUDE.example.md CLAUDE.md
```

Dann öffne `CLAUDE.md` und fülle die Lücken (5 Minuten). So musst du es nicht in jedem Gespräch wiederholen.

Oder lass Claude die erste Fassung schreiben:

```
Sieh dir dieses Projekt an und plane eine kurze CLAUDE.md nach ../claude-starter-kit/templates/CLAUDE.example.md.
Zeig mir zuerst den Plan und ändere nichts, bis ich zustimme.
Führe danach Installation, Typprüfung, Lint und Tests aus und notiere, was funktioniert und was nicht.
Lies jedes Skript, bevor du es startest. Lass alles weg, was deployt, veröffentlicht oder etwas verschickt, und führe es als Warnung auf.
```

Macht Claude einen Fehler, der sich wiederholen könnte, kommt er als Regel in die Datei.

---

## 2. Die Core-Skills installieren (ein Befehl)

```bash
cd ../claude-starter-kit
./install.sh            # interaktiv — zeigt Diffs und sichert deine Fassung vor dem Überschreiben
# oder komplett ohne Rückfragen:
./install.sh --yes
```

Der Installer richtet alle unten aufgeführten Core-Skills und Agents und den Hook `kit-guard` ein. Mit `--no-agents` überspringst du die deutschen Rechts- und Steuer-Agents. Die Vorlage für `settings.json` wird nur bei fehlender Einstellungsdatei kopiert. Hast du schon eine, bleibt sie unverändert und der Hook ist erst aktiv, wenn du [zwei Blöcke übernimmst](docs/13-guardrails-and-review.md#the-guard-hook).

| Skill | Wofür |
|---|---|
| `council` | Entscheidung anstehend (Feature X bauen? Plan A oder B?)? Claude spielt 5 Perspektiven durch (Visionär, Kritiker, Kreativer, Skeptiker, Logiker), benennt die Widersprüche, gibt eine klare Empfehlung. Kein Rumdrucksen. |
| `scrape` | Read-only Daten von einer Webseite als sauberes JSON ziehen. |
| `skillify` | Einen erfolgreichen `/scrape` als wiederverwendbares Skript ablegen — beim nächsten Mal instant. |
| `canary` | Nach dem Deploy die Live-URL überwachen und nur bei echten Regressionen alarmieren (relativ zur Baseline, nicht absolut). |
| `hygiene` | Unsichtbare Unicode-Zeichen aus Text und Metadaten aus Bildern entfernen — vor dem Versand, vor dem Import, vor dem Upload. |
| `app-security-check` | Den Code der eigenen App gegen die zehn Lücken prüfen, die KI-gebaute Apps am häufigsten haben (XSS, IDOR, offenes `/admin`, Schlüssel im Browser, fehlende RLS, Prompt-Injection, selbst Admin werden, erratbare Codes, `.env` in Git, ungeprüfte Uploads). Beleg je Punkt, konkrete Korrekturen. |
| [verifizieren](skills/verifizieren/SKILL.de.md) | Abgeschlossene Arbeit mit frischen Belegen aus der Zielumgebung prüfen. |
| [debuggen](skills/debuggen/SKILL.de.md) | Einen Fehler nachstellen, die Ursache messen und die Korrektur prüfen. |
| [tdd](skills/tdd/SKILL.de.md) | Jeweils ein Verhalten mit beobachteten roten und grünen Testläufen prüfen. |
| [review-feedback](skills/review-feedback/SKILL.de.md) | Vorliegende Review-Befunde am Code prüfen und bestätigte Befunde bearbeiten. |
| [unlazy](skills/unlazy/SKILL.md) | Abschlusskriterien für größere Aufgaben festlegen und ihre Belege erneut prüfen. Der Installer registriert den optionalen Stop-Hook nicht. |
| [grill](skills/grill/SKILL.md) | Einen Plan in Fragerunden mit einer Empfehlung pro Entscheidung schärfen. |
| [web-design-guidelines](skills/web-design-guidelines/SKILL.md) | UI-Code anhand der mitgelieferten Web Interface Guidelines von Vercel Labs prüfen. |
| [property-based-testing](skills/property-based-testing/SKILL.md) | Eigenschaftstests entwerfen, prüfen und Fehler eingrenzen. |
| [design-regeln](skills/design-regeln/SKILL.md) | Navigation, Oberflächentexte sowie Lade-, Leer- und Fehlerzustände prüfen. |
| [ki-floskeln-de](skills/ki-floskeln-de/SKILL.md) | Wiederkehrende Floskeln und austauschbare Formulierungen in deutschen Texten finden. |
| [skill-audit](skills/skill-audit/SKILL.md) | Messen, wie viel Text deine Skills in jede Sitzung bringen, Fehler und Überschneidungen finden, Skills einzeln stilllegen. |
| [setup-check](skills/setup-check/SKILL.md) | Berechtigungen, Hooks, MCP-Server, Agents und `CLAUDE.md` auf Risiken und Ballast prüfen. |
| [ship](skills/ship/SKILL.md) | Eine fertige Änderung mit Belegen bis zum geprüften Pull Request bringen. Gemergt wird nur auf deine Ansage. |
| [founder-check](skills/founder-check/SKILL.md) | Vor dem Bauen Nachfrage, Fokus und wahrscheinliche Gründe fürs Scheitern prüfen. |
| [handoff](skills/handoff/SKILL.md) | Den Stand so aufschreiben, dass eine frische Sitzung weitermachen kann. |
| [code-mode](skills/code-mode/SKILL.md) | Lesende Werkzeugaufrufe in einem Skript bündeln und die Einsparung messen. |

**Agents** arbeiten in einem eigenen Kontext. Protokolle und Zwischenstände bleiben so aus deinem Gespräch.

| Agent | Wofür |
|---|---|
| [`code-reviewer`](agents/code-reviewer.md) | Prüft eine fertige Änderung. Meldet einen Fehler nur mit Zeile, Auslöser und fehlender Absicherung. |
| [`security-reviewer`](agents/security-reviewer.md) | Sucht ausnutzbare Lücken, bevor Anmeldung, Zahlung, Uploads oder Webhooks live gehen. |
| [`database-reviewer`](agents/database-reviewer.md) | Prüft Migrationen, Abfragen und Zugriffsregeln, bevor sie echte Daten treffen. |
| [`test-reviewer`](agents/test-reviewer.md) | Fragt, ob die Tests einen Fehler wirklich finden würden. |
| [`plan-critic`](agents/plan-critic.md) | Greift einen Plan an, bevor Code entsteht. |
| [`bug-hunter`](agents/bug-hunter.md) | Findet die Ursache eines Fehlers, belegt sie und liefert eine kleine Nachstellung. |
| [`build-fixer`](agents/build-fixer.md) | Bringt einen kaputten Build mit der kleinsten Änderung wieder zum Laufen. |
| [`simplifier`](agents/simplifier.md) | Schlägt vor, wie funktionierender Code kleiner und klarer wird. |
| [`researcher`](agents/researcher.md) | Beantwortet eine offene Frage mit Quellen. |
| [`app-tester`](agents/app-tester.md) | Benutzt deine laufende App wie ein Mensch und meldet, was nicht funktioniert. |
| [`fact-checker`](agents/fact-checker.md) | Prüft jede Behauptung in einem Text gegen echte Quellen. |
| [`docs-checker`](agents/docs-checker.md) | Vergleicht README und Doku mit dem, was der Code tut. |
| [`release-checker`](agents/release-checker.md) | Entscheidet mit Belegen, ob der Stand veröffentlicht werden kann. |
| [`legal-de`](agents/legal-de.md), [`tax-de`](agents/tax-de.md) | Deutsche Rechts- und Steuerrecherche mit Quellen. |

**Schutz**

| Baustein | Wofür |
|---|---|
| Hook [`kit-guard`](hooks/kit-guard.py) | Stoppt übersprungene Git-Hooks, einfache Force-Pushes, Git-Befehle, die noch nicht committete Arbeit löschen würden, `curl … \| bash` und Änderungen an einer vorhandenen Linter-Konfiguration. |
| Hook [`stop-check`](hooks/stop-check.py) | Startet deine Typprüfung oder Tests, bevor Claude „fertig“ sagt. Du schaltest ihn pro Projekt ein. |
| Hook [`format-on-edit`](hooks/format-on-edit.py) | Formatiert jede Datei, die Claude ändert, mit deinem eigenen Formatierer. Du [schaltest ihn pro Projekt ein](docs/13-guardrails-and-review.md#format-after-every-edit). |
| Git-Hook [`pre-commit`](templates/git-hooks/pre-commit) | Stoppt einen Commit, der einen Schlüssel oder eine `.env`-Datei enthält. Du kopierst ihn in ein Projekt. |
| [`statusline`](hooks/statusline.py) | Zeigt Ordner, Branch, Modell und wie voll der Kontext ist. Du schaltest sie ein. |
| `python3 kit.py doctor` | Prüft, ob der Schutz eingetragen ist und wirklich sperrt. |
| Sperrregeln in [`settings.example.json`](settings.example.json) | Verhindern, dass Claude `.env`-Dateien, `~/.ssh` und `~/.aws` mit seinen Dateiwerkzeugen liest. |
| [`CLAUDE.global.example.md`](templates/CLAUDE.global.example.md) | Kurze Arbeitsregeln für alle Projekte: erst suchen, dann bauen, mit Beleg delegieren, vor „fertig“ prüfen. |

Funktionsweise und Abschalten: [Anleitung zu Schutz und Prüfung](docs/13-guardrails-and-review.md) (englisch). Der Vergleich: [dieses Kit neben ECC](docs/14-kit-vs-ecc.md) (englisch).

### Weitere Skills nach Thema

Der Kern bleibt absichtlich klein. Dazu liegen 197 geprüfte Skills aus 17 Open-Source-Projekten in Paketen bereit:

| Paket | Skills | Wofür |
|---|---|---|
| `engineering` | 26 | Planen, entwerfen, aufteilen und größere Änderungen abschließen |
| `web` | 8 | React, Angular, Vue, Nuxt, Vite, Übersetzungen und Tempo |
| `backend-data` | 11 | Postgres, MySQL, Prisma, Migrationen, Betrieb |
| `languages` | 13 | Go, Rust, Kotlin, C++, Rails, Django, TypeScript |
| `mobile` | 27 | Expo, React Native, Swift, Flutter, App-Stores |
| `design` | 15 | Feinschliff, Animation, Grafiken |
| `marketing` | 36 | SEO, Texte, Kampagnen, Preise, Launch |
| `sales` | 29 | Recherche, Ansprache, Deal-Prüfung, Forecast |
| `business` | 12 | Verträge, Einstellung, Kundensuche, Support, Marktrecherche |
| `security` | 9 | Eigenen Code, Pipelines und Abhängigkeiten prüfen |
| `cloudflare-stack` | 7 | Workers, Durable Objects, E-Mail |
| `payments` | 4 | Stripe |

```bash
python3 kit.py list design               # Inhalt eines Pakets
python3 kit.py info gestures             # Herkunft, Lizenz, was du vorher wissen solltest
python3 kit.py install design            # ganzes Paket oder einzelne Skills mit Namen
python3 kit.py status                    # außerdem: update, remove

# nur für ein Projekt: im Projektordner ausführen
python3 ../claude-starter-kit/kit.py --claude-dir ./.claude install web
```

Jeder Skill kommt aus seinem Originalprojekt mit festem Stand und wird nur installiert, wenn die Prüfsumme stimmt. Nimm nur die Pakete, die du brauchst: Jeder installierte Skill bringt seine Beschreibung in jede Sitzung mit. Auswahl und vollständige Liste: [Skill-Pakete](docs/15-skill-packs.md) (englisch).

Probier's: tippe in Claude Code `/council Soll ich heute Sport machen?` — so sieht das aus ([GIF oben](#claude-starter-kit), [wie es entsteht](assets/council-demo/)).

<details>
<summary><b>Noch ein Beispiel als Text</b> — andere Frage, aufklappen 👇</summary>

<br>

> **Frage:** `/council Soll ich als Solo-Gründer meine Zeit diesen Monat ins nächste Feature oder in Marketing stecken?`

**Entscheidung** — Soll ein Solo-Gründer diesen Monat die verfügbare Zeit ins nächste Feature oder in Marketing stecken?

**Visionär** — Marketing jetzt heißt: die ersten echten Nutzer, echtes Feedback, eine Story. Ein Feature mehr in einem Produkt, das keiner sieht, verpufft — Reichweite ist der Hebel, der in zwei Jahren über Leben oder Tod entscheidet.

**Kritiker** — Die Frage tut so, als wären beide Optionen gleich weit. Sind sie nicht: „Feature" ist konkret und in deiner Hand, „Marketing" ist bei den meisten Gründern ein diffuses „irgendwie Reichweite" ohne Kanal, ohne Botschaft. Vages Marketing schlägt kein Feature.

**Kreativer** — Warum entweder/oder in Monatsblöcken? Bau das Feature *als* Marketing: ein einziges sichtbares Feature öffentlich in Build-in-Public-Posts entwickeln — ein Artefakt, das gleichzeitig Produkt und Reichweite ist.

**Skeptiker** — Ein Monat Marketing ohne fertiges Kern-Produkt zieht Nutzer an, die sofort wieder abspringen — und ein verbrannter erster Eindruck kommt teuer zurück. Reversibel ist beides, ein schlechter Launch nicht.

**Logiker** — Nüchtern: Wie viele zahlende Nutzer hast du? Bei 0 ist der Engpass Distribution, nicht Funktionsumfang — dann bringt Feature Nr. n+1 mathematisch 0 × Nutzen. Erst wenn Nutzer da sind und an einer fehlenden Funktion scheitern, dreht sich die Rechnung.

**Konflikt** — Visionär und Kritiker stehen frontal: „Reichweite ist alles" vs. „dein Marketing ist zu vage, um was zu bringen." Der Logiker entscheidet den Streit über eine einzige Zahl — die aktuelle Nutzerzahl.

**Synthese** — Ich gehe mit dem Logiker und dem Kreativen, gegen den reinen Feature-Reflex. Bei fast keinem zahlenden Nutzer ist das Feature Selbstbeschäftigung; die Zeit muss in Distribution. Aber der Kritiker hat recht, dass unspezifisches Marketing wertlos ist — deshalb nicht „Marketing" abstrakt, sondern das eine Feature sichtbar in der Öffentlichkeit bauen, so dass Produktarbeit und Reichweite dasselbe werden.

**Empfehlung** — Steck den Monat in *einen* konkreten Distributionskanal und bau dein nächstes Feature öffentlich darin — nicht ins stille Weiterprogrammieren.

**Was diese Empfehlung umkippen würde**
- Du hast bereits zahlende Nutzer, die konkret an einer fehlenden Funktion scheitern.
- Ein verbindlicher Kunde/Deal hängt an genau diesem Feature.
- Dir fehlt ein funktionierendes Kern-Produkt, das man überhaupt zeigen kann.

</details>

> Kopiere für einen einzelnen Skill den kompletten Skill-Ordner nach `~/.claude/skills/`. So kommen Referenzen, Skripte und Lizenz mit.

---

## 3. Auto-Memory verstehen (5 Min lesen, kein Install)

Claude Code merkt sich automatisch Sachen über dich zwischen Conversations — wer du bist, wie du arbeitest, was deine Projekte sind. Das ist die unterschätzte Killer-Funktion.

Lies kurz [`docs/02-memory-system.md`](docs/02-memory-system.md). Dann in deiner nächsten Conversation einfach Claude sagen: "Ich bin <Rolle>, arbeite hauptsächlich an <Projekt>, bevorzuge <Stil>." Es legt das automatisch ab und benutzt es ab dann immer.

---

**Das war's. Du bist startklar.**

Hat dir das einen Nachmittag Doku-Wühlen gespart? Ein ⭐ hilft anderen im DACH-Raum, das Kit zu finden.

---

## Was noch im Repo liegt (optional)

| Was | Wofür |
|---|---|
| [`docs/01-getting-started.de.md`](docs/01-getting-started.de.md) | Das mentale Modell hinter Claude Code (Settings vs CLAUDE.md vs Memory vs Skills vs Agents) |
| [`docs/04-the-daily-loop.md`](docs/04-the-daily-loop.md) | **Wie du Claude durch echte Aufgaben fährst** — explore → plan → code → commit, Kontext-Disziplin, Verifizierung, Session-Übergabe |
| [`docs/03-skills-vs-agents.md`](docs/03-skills-vs-agents.md) | Wann Skills, wann Agents — die häufigste Verwechslung |
| [`docs/05-self-healing-apps.md`](docs/05-self-healing-apps.md) | **Apps, die sich aus ihrer Nutzung selbst reparieren** — synthetischer Nutzer + Fix-Agent, nächtlich, mit harten Sicherheits-Leitplanken |
| [`docs/06-linear-issues.md`](docs/06-linear-issues.md) | **Claude an einen Issue-Tracker (Linear) hängen** — Funde sicher ablegen statt unbeaufsichtigt fixen; das Gating-Pattern |
| [`docs/07-mcps.md`](docs/07-mcps.md) | **MCP-Übersicht** — die kuratierte Shortlist (Linear, Sentry, Supabase), Setup mit einer Zeile, Pairing mit Self-Heal |
| [`docs/08-third-party-accounts.md`](docs/08-third-party-accounts.md) | **Welche Drittanbieter-Accounts du wofür brauchst** — Sign-up-Links, Free-Tier-Status, was das Kit minimal vs erweitert braucht |
| [`docs/09-seo.md`](docs/09-seo.md) | **SEO mit einer Mess-Engine** — das `claude-seo`-Plugin sauber installieren (`/seo audit <url>`), die Python-Deps-Falle auf macOS umgehen, und welche Fixes wirklich Rankings bewegen |
| [`docs/10-token-efficiency.md`](docs/10-token-efficiency.md) | **Token-Effizienz — was wirklich hilft, was Hype ist** — warum `CLAUDE.md` der echte Hebel ist, und wie du jedes „70× weniger Tokens"-Tool in 10 Minuten am eigenen Repo misst statt es zu glauben |
| [`docs/13-guardrails-and-review.md`](docs/13-guardrails-and-review.md) | **Schutz, unabhängige Prüfung, Skill-Audit** (englisch): was der Hook stoppt, wie du Regeln abschaltest, wie du den Prüf-Agent beauftragst |
| [`docs/14-kit-vs-ecc.md`](docs/14-kit-vs-ecc.md) | **Dieses Kit neben ECC** (englisch): was wer besser macht, was wir übernommen und was wir weggelassen haben |
| [`docs/15-skill-packs.md`](docs/15-skill-packs.md) | **Skill-Pakete** (englisch): wie ausgewählt wurde, vollständige Liste mit Herkunft und Lizenz |
| [`docs/16-code-mode.md`](docs/16-code-mode.md) | **Code Mode** (englisch) für rein lesende Tool-Abläufe mit einem wiederholbaren Messvergleich |
| [`kit.py`](kit.py) | Installer für die Skill-Pakete |
| [Erweitertes Setup](docs/11-advanced-setup.de.md) | Optionale Modellrollen mit Claude, Codex, Gemini und Ollama, Preise und Datengrenzen, Gemini-Programmierung im abgesicherten Worktree und ein Einstieg mit Claude Pro allein. |
| [Agententeams](docs/12-agent-teams.de.md) | **Wann mehr Agenten helfen und wann sie nur mehr kosten**: Teamgröße, kurzlebige Agenten, Auftragsvorlage und gebündelte Prüfung, gestützt auf Messwerte von Anthropic und eigene |
| [`agents/legal-de.md`](agents/legal-de.md) + [`agents/tax-de.md`](agents/tax-de.md) | **Echte deutsche Recht- und Steuer-Recherche-Agenten** als Praxis-Beispiel wie ein Domain-Agent aufgebaut wird (Quellenpflicht, Disclaimer, Workflow) |
| [`templates/memory/`](templates/memory/) | Beispiel wie Memory-Einträge aussehen sollten |
| [`templates/desktop-launchers/`](templates/desktop-launchers/) | **Doppelklick-Starter** für Mac (`.command`) + Windows (`.bat`) — Claude direkt im Skip-Permissions-Modus |
| [`templates/upload-hardening/`](templates/upload-hardening/) | **Uploads absichern** — EXIF/GPS aus Bildern entfernen, bevor sie im Storage landen (TypeScript, ohne Abhängigkeiten, verlustfrei) |
| [`install.sh`](install.sh) | One-Command-Installer für alles oben (`--yes`, `--packs design,web`, `--with-pro`, `--no-agents`, `--with-launcher`) |
| [`pro/skills/`](pro/skills/) | **Optionaler Pro-Layer**: 6 Skills gebundelt (`autoplan`, `spec`, `second-opinion`, `compliance`, `fal-ai`, `openai-image`) + 5 obra-Skills geklont |
| [`pro/self-heal/`](pro/self-heal/) | **Lauffähiges Self-Healing**: synthetischer Playwright-Nutzer + Fix-PR-Agent + launchd/cron-Template |

Wenn du die deutschen Agents einzeln installieren willst:
```bash
mkdir -p ~/.claude/agents
cp agents/legal-de.md agents/tax-de.md ~/.claude/agents/
```

---

## Pro-Layer (optional)

Schwerere Workflow-Skills, opt-in:

```bash
./install.sh --with-pro      # Core + Pro in einem
# oder nur Pro:
cd pro/skills && ./install-pro-skills.sh
```

- **Gebundelt** (in diesem Repo, MIT):
  - `autoplan`, `spec` (gstack-derived) — Plan durch Multi-Lens-Review; vage Idee → ausführbare Spec
  - `second-opinion` — zweites Modell reviewt deinen Code adversarial: OpenAI Codex wenn eingeloggt, sonst kostenlos & lokal via Ollama
  - `compliance` — Quartals-Audit-Pattern (Aikido + Supabase Advisors + Prowler)
  - `fal-ai`, `openai-image` — direkter API-Zugriff für Marketing-Creative (BYO Key)
- **Geklont** (obra/superpowers, MIT): `when-stuck`, `root-cause-tracing`, `inversion-exercise`, `dispatching-parallel-agents`, `subagent-driven-development`.

`autoplan`/`spec` rufen optionale Companion-Skills (Frontend-Design, ein unabhängiger Reviewer = `second-opinion`) — fehlen die, wird die Phase sauber übersprungen. Details: [`pro/skills/README.md`](pro/skills/README.md).

Außerdem im Pro-Layer: [`pro/dreaming/`](pro/dreaming/) — ein nächtlicher Memory-Curator, der deine Auto-Memory dedupliziert, veraltete Einträge findet und den Index synchron hält (launchd/cron-Template inklusive).

---

## Self-Healing: Apps, die sich aus ihrer Nutzung reparieren (optional)

Ein nächtlicher Loop, der echte Bugs in deinen Apps findet und Fix-PRs aufmacht — **ohne dass ein einziger echter Nutzer nötig ist**, und mit Leitplanken, die verhindern, dass etwas unbeaufsichtigt live geht.

```
  synthetischer Nutzer   →   Fehler-Erfassung      →   Fix-Agent
  (klickt Happy-Paths)       (Monitor + run.mjs)       (Claude Code → PR)
```

- **Bau keinen schlechteren Sentry.** Für echten Traffic: einen echten Error-Monitor einbinden.
- **Der eigentliche Hebel ist der synthetische Nutzer** — Playwright klickt jede Nacht die Hauptflows durch, fängt Console-/Page-Errors, fehlgeschlagene Requests, HTTP-5xx.
- **Der Fix-Agent gehört dir:** Dry-Run per Default, gedeckelt pro Lauf, **öffnet PRs, mergt nie**, sensible Repos (echte Kunden/Billing) sind **issue-only**.

Setup in [`pro/self-heal/README.md`](pro/self-heal/README.md), das Warum in [`docs/05-self-healing-apps.md`](docs/05-self-healing-apps.md).

```bash
cd pro/self-heal && npm install && npx playwright install chromium
node synthetic/run.mjs            # Funde nach synthetic/reports/
node agent/fix.mjs                # DRY-RUN — zeigt nur, was es fixen würde
```

---

## MCPs: Claude an deine echten Tools anbinden (optional)

[MCPs (Model Context Protocol servers)](https://modelcontextprotocol.io) sind, wie Claude Code mit Außenwelt spricht — Issue-Tracker, Error-Monitor, DB, CRM. Die kuratierte Shortlist, die zum Rest des Kits passt:

```bash
claude mcp add --transport sse  linear   https://mcp.linear.app/sse      # safe landing für „found, don't fix yet"
claude mcp add --transport http sentry   https://mcp.sentry.dev/mcp      # echter Error-Monitor für Self-Heal
claude mcp add --transport http supabase https://mcp.supabase.com/mcp    # Schema/SQL/Logs, falls dein Stack Supabase ist
```

OAuth beim ersten Call, kein API-Key in `.env`. Nur die hinzufügen, die zum Stack passen. Details + Gating-Pattern: [`docs/07-mcps.md`](docs/07-mcps.md) + [`docs/06-linear-issues.md`](docs/06-linear-issues.md).

---

## Desktop-Launcher: Doppelklick statt Terminal (optional)

Die Desktop-Starter öffnen Claude Code mit `--dangerously-skip-permissions` und überspringen die Rückfragen zur Werkzeugfreigabe. Die Installation ist freiwillig. Auf macOS brauchst du `--with-launcher` oder stimmst im interaktiven Installer zu. Bei `./install.sh --yes` allein wird der Starter nicht installiert. Unter Windows kopierst du ihn von Hand.

**Mac:**
```bash
./install.sh --with-launcher
# legt ~/Desktop/start-claude.command an, ausführbar, fertig.
```

**Windows:**
```cmd
copy templates\desktop-launchers\start-claude.bat "%USERPROFILE%\Desktop\"
```

Details + Troubleshooting: [`templates/desktop-launchers/README.md`](templates/desktop-launchers/README.md).

---

## Faktencheck (optional)

[claude-faktencheck](https://github.com/CommsConnectgmbh/claude-faktencheck) ist ein separates, kostenloses Schwester-Repo unter der MIT-Lizenz und benötigt nur `python3`: Der Skill `/faktencheck` verlangt Quellen für Behauptungen und zitiert zuerst, bevor er auswertet; der Agent `faktenpruefer` prüft unabhängig mit frischem Kontext.
Der Hook `paket-check` prüft vor npm/pip/cargo-Installationen bei npm, PyPI und crates.io, ob das Paket existiert und mindestens 30 Tage alt ist; `beleg-stopp` hält an, wenn Code geändert, aber nicht geprüft wurde, oder Erfolg ohne Prüfung behauptet wird.
Das bietet keine Garantie gegen Halluzinationen.

```bash
git clone https://github.com/CommsConnectgmbh/claude-faktencheck && cd claude-faktencheck && ./install.sh
```

Details: [claude-faktencheck](https://github.com/CommsConnectgmbh/claude-faktencheck).

---

## Lizenz

Für das Starter-Kit gilt die [MIT-Lizenz](LICENSE). Diese Skills stehen unter CC BY-SA 4.0:

- [`property-based-testing`](skills/property-based-testing/LICENSE), bearbeitet nach Trail of Bits. [Herkunft und Änderungen](skills/property-based-testing/QUELLE.txt)
- [`ki-floskeln-de`](skills/ki-floskeln-de/LICENSE), bearbeitet nach `humanizer-de` und Beiträgen aus Wikipedia. [Namensnennung und Änderungen](skills/ki-floskeln-de/QUELLE.txt)

Die Skill-Pakete sind nicht Teil dieses Repos. Jeder Skill behält die Lizenz seiner Quelle. `python3 kit.py info <skill>` zeigt sie an, und sie liegt neben der installierten Kopie.

Die Beweisregeln in `code-reviewer` sind nach ECC (MIT) bearbeitet. [Herkunft und Änderungen](agents/QUELLE-code-reviewer.txt).

Die mitgelieferten MIT-Skills behalten ihre Lizenzhinweise. [`unlazy` von Leonxlnx](skills/unlazy/QUELLE.txt), [`grill` nach Matt Pocock](skills/grill/QUELLE.txt) und [`web-design-guidelines` nach Vercel Labs](skills/web-design-guidelines/QUELLE.txt).

---

Gebaut von [Rainer Roloff](https://rainerroloff.de) — mehr Projekte rund um Claude Code und ein „Schreib mir" auf [rainerroloff.de](https://rainerroloff.de).
