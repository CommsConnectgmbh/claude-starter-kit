[Deutsch](README.de.md) · **English**

# claude-starter-kit

**Skills, agents, CLAUDE.md templates and a 10-minute setup for Claude Code. English first, with German versions of the README and setup guides.**

This is the foundation one founder used to ship 12 real apps alongside a day job — packaged as a public starter kit. Built for anyone who freshly installed [Claude Code](https://docs.claude.com/en/docs/claude-code) and wants a good setup without digging through the docs. Everything below works in English, and the bundled `council` skill answers in whatever language you ask.

[![CI](https://github.com/CommsConnectgmbh/claude-starter-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/CommsConnectgmbh/claude-starter-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/CommsConnectgmbh/claude-starter-kit?style=social)](https://github.com/CommsConnectgmbh/claude-starter-kit/stargazers)

![/council in action — Claude runs five perspectives on a decision and gives one clear recommendation](assets/council-demo-en.gif)

*One of the bundled skills: `/council` runs five perspectives on a decision and gives one clear recommendation — real recording.*

---

**You just installed [Claude Code](https://docs.claude.com/en/docs/claude-code). Now what?**

Do these three things and you have a solid setup. Ten minutes.

---

## 1. Put a CLAUDE.md into your project

`CLAUDE.md` is a small file in your project's root. Claude reads it automatically on every request. It holds: what the project is, which commands exist (`npm run dev`, `pytest`, etc.), and what Claude must NOT do.

```bash
git clone https://github.com/CommsConnectgmbh/claude-starter-kit.git
cd your-project
cp ../claude-starter-kit/templates/CLAUDE.example.md CLAUDE.md
```

Then open `CLAUDE.md` and fill in the blanks (5 minutes). Saves you from repeating it in every conversation.

Or let Claude write the first version:

```
Look at this project and plan a short CLAUDE.md based on ../claude-starter-kit/templates/CLAUDE.example.md.
Show me the plan first and change nothing until I agree.
Then run the install, type check, lint and test commands and write down what works and what does not.
Read a script before you run it. Skip everything that deploys, publishes or sends something, and list it as a warning.
```

When Claude makes a mistake that could happen again, add it to the file as a rule.

---

## 2. Install the core skills (one command)

```bash
cd ../claude-starter-kit
./install.sh            # interactive — shows diffs and saves your version before overwriting
# or fully non-interactive:
./install.sh --yes
```

This installs all core skills and agents listed below and the `kit-guard` hook. Use `--no-agents` to skip the German legal and tax agents. The installer adds the `settings.json` template only when no settings file exists. If you already have one, it stays untouched and the hook stays off until you [merge two blocks](docs/13-guardrails-and-review.md#the-guard-hook).

| Skill | For what |
|---|---|
| `council` | A decision on the table (build feature X? plan A or B?)? Claude runs 5 perspectives (Visionary, Critic, Creative, Skeptic, Logician), names the contradictions, and gives one clear recommendation. No hedging. |
| `scrape` | Pull read-only data from a website as clean JSON. |
| `skillify` | Turn a successful `/scrape` into a reusable script — instant next time. |
| `canary` | After a deploy, watch the live URL and alert only on real regressions (relative to a baseline, not absolute). |
| `hygiene` | Strip invisible Unicode from text and metadata from images — before sending, before importing, before uploading. |
| `app-security-check` | Check your own app's code against the ten holes AI-built apps most often ship with (XSS, IDOR, open `/admin`, keys in the browser, missing RLS, prompt injection, self-made admins, guessable codes, `.env` in git, unchecked uploads). Evidence per point, concrete fixes. |
| [verifizieren](skills/verifizieren/SKILL.md) | Verify completion with fresh evidence from the target environment. |
| [debuggen](skills/debuggen/SKILL.md) | Reproduce a bug, measure its cause and verify the fix. |
| [tdd](skills/tdd/SKILL.md) | Test one behavior at a time with observed failing and passing runs. |
| [review-feedback](skills/review-feedback/SKILL.md) | Validate existing review findings against the code and act on confirmed findings. |
| [unlazy](skills/unlazy/SKILL.md) | Define completion checks and re-verify the evidence for substantial tasks. The installer does not register its optional Stop hook. |
| [grill](skills/grill/SKILL.md) | Work through a plan in interactive rounds with a recommendation for each decision. |
| [web-design-guidelines](skills/web-design-guidelines/SKILL.md) | Review UI code against Vercel Labs' bundled Web Interface Guidelines. |
| [property-based-testing](skills/property-based-testing/SKILL.md) | Design, review, and debug property-based tests. |
| [design-regeln](skills/design-regeln/SKILL.md) | Review navigation, interface copy, and loading, empty, and error states. |
| [ki-floskeln-de](skills/ki-floskeln-de/SKILL.md) | Spot recurring filler and generic phrasing in German prose. |
| [skill-audit](skills/skill-audit/SKILL.md) | Measure what your installed skills cost per session, find faults and overlaps, retire skills one by one. |
| [setup-check](skills/setup-check/SKILL.md) | Check permissions, hooks, MCP servers, agents and `CLAUDE.md` for risk and waste. |
| [ship](skills/ship/SKILL.md) | Take a finished change to a reviewed pull request with evidence. Merges only when you say so. |
| [founder-check](skills/founder-check/SKILL.md) | Before building: test demand, focus and likely reasons for failure. |
| [handoff](skills/handoff/SKILL.md) | Write down the state so a fresh session can continue. |
| [code-mode](skills/code-mode/SKILL.md) | Chain read-only tool calls in code and measure what it saves. |

**Agents** work in their own context, so logs and drafts stay out of your conversation.

| Agent | For what |
|---|---|
| [`code-reviewer`](agents/code-reviewer.md) | Reviews a finished change. Reports a defect only with line, trigger and missing safeguard. |
| [`security-reviewer`](agents/security-reviewer.md) | Looks for exploitable holes before you ship login, payments, uploads or webhooks. |
| [`database-reviewer`](agents/database-reviewer.md) | Checks migrations, queries and access policies before they reach real data. |
| [`test-reviewer`](agents/test-reviewer.md) | Asks whether the tests would really catch a bug. |
| [`plan-critic`](agents/plan-critic.md) | Attacks a plan before any code exists. |
| [`bug-hunter`](agents/bug-hunter.md) | Finds the proven cause of one bug and returns a small reproduction. |
| [`build-fixer`](agents/build-fixer.md) | Gets a broken build running again with the smallest change. |
| [`simplifier`](agents/simplifier.md) | Suggests how working code could be smaller and clearer. |
| [`researcher`](agents/researcher.md) | Answers one open question with sources. |
| [`app-tester`](agents/app-tester.md) | Uses your running app like a person and reports what breaks. |
| [`fact-checker`](agents/fact-checker.md) | Checks every claim in a text against real sources. |
| [`docs-checker`](agents/docs-checker.md) | Compares README and docs with what the code does. |
| [`release-checker`](agents/release-checker.md) | Decides with evidence whether the state is ready to ship. |
| [`legal-de`](agents/legal-de.md), [`tax-de`](agents/tax-de.md) | German legal and tax research with sources (in German). |

**Guardrails**

| Part | For what |
|---|---|
| [`kit-guard`](hooks/kit-guard.py) hook | Stops skipped git hooks, plain force pushes, git commands that would delete uncommitted work, `curl … \| bash` and edits to an existing linter config. |
| [`stop-check`](hooks/stop-check.py) hook | Runs your type check or tests before Claude says "done". You switch it on per project. |
| [`format-on-edit`](hooks/format-on-edit.py) hook | Formats each file Claude edits with your own formatter. You [switch it on per project](docs/13-guardrails-and-review.md#format-after-every-edit). |
| [`pre-commit`](templates/git-hooks/pre-commit) git hook | Stops a commit that contains a key or a `.env` file. You copy it into a project. |
| [`statusline`](hooks/statusline.py) | Shows folder, branch, model and how full the context is. You switch it on. |
| `python3 kit.py doctor` | Checks that the guard is registered and really blocks. |
| Deny rules in [`settings.example.json`](settings.example.json) | Stop Claude from reading `.env` files, `~/.ssh` and `~/.aws` with its file tools. |
| [`CLAUDE.global.example.md`](templates/CLAUDE.global.example.md) | Short working rules for all projects: search before building, delegate with evidence, verify before "done". |

How they work and how to switch them off: [guardrails guide](docs/13-guardrails-and-review.md). How it compares: [this kit next to ECC](docs/14-kit-vs-ecc.md).

### More skills by topic

The core stays small on purpose. On top of it, 197 reviewed skills from 17 open-source projects are ready in packs:

| Pack | Skills | For what |
|---|---|---|
| `engineering` | 26 | Plan, design, split and finish larger changes |
| `web` | 8 | React, Angular, Vue, Nuxt, Vite, translations and speed |
| `backend-data` | 11 | Postgres, MySQL, Prisma, migrations, operations |
| `languages` | 13 | Go, Rust, Kotlin, C++, Rails, Django, TypeScript |
| `mobile` | 27 | Expo, React Native, Swift, Flutter, store releases |
| `design` | 15 | Interface polish, animation, visual assets |
| `marketing` | 36 | SEO, copy, campaigns, pricing, launch |
| `sales` | 29 | Research, outreach, deal reviews, forecasts |
| `business` | 12 | Contracts, hiring, customers, support tickets, market research |
| `security` | 9 | Audit your own code, pipelines, dependencies and skills |
| `cloudflare-stack` | 7 | Workers, Durable Objects, email, deployment |
| `payments` | 4 | Stripe integration |

```bash
python3 kit.py list design               # what is in a pack
python3 kit.py info gestures             # source, license, what to know before installing
python3 kit.py install design            # whole pack, or single skills by name
python3 kit.py status                    # also: update, remove

# only for one project: run this in the project folder
python3 ../claude-starter-kit/kit.py --claude-dir ./.claude install web
```

Every skill comes from its original project at a fixed commit and is installed only if its checksum matches. Take the packs you need: each installed skill adds its description to every session. How we chose, and the full list: [skill packs](docs/15-skill-packs.md).

Try it: type `/council Should I ship my half-built feature to ten users now, or finish it first?` in Claude Code — this is what it looks like ([GIF above](#claude-starter-kit), [how it's made](assets/council-demo/)).

<details>
<summary><b>Another example as text</b> — different question, click to expand 👇</summary>

<br>

> **Question:** `/council Should I spend this month building the next feature, or on marketing to get my first users?`

**Decision** — Spend this month building the next feature, or spend it on marketing to acquire the first users?

**Visionary** — Marketing now means your first ten users start feeding you real signal — every future feature gets built against reality instead of guesswork, compounding for years. First users also become case studies, referrals, and the story you tell the next hundred. The feature can wait; a live feedback loop can't.

**Critic** — The framing assumes the product is already good enough to market — that's the unexamined claim. It also treats "a feature" and "marketing" as month-sized blocks, when both are really weeks of work plus indefinite iteration. And "first users" hides the real question: paying users, or just signups?

**Creative** — Why one whole month on either? A third path: spend one week shipping the feature *as* the marketing — build the smallest thing that gives you something worth talking about, then spend the rest reaching out to 30 hand-picked prospects. Or skip both and do 15 customer interviews first to learn whether the missing feature is even the blocker to adoption.

**Skeptic** — Building a feature nobody has asked for is the most reversible-looking but most expensive mistake: a month gone, zero validation, and you still don't know if anyone wants it. Marketing's downside is smaller — worst case you get rejection, which is itself data. The asymmetry favors marketing.

**Logician** — With zero users, feature-value is unmeasurable — you have no denominator. Marketing produces a countable output (conversations, signups, conversion rate) within the month; building does not. One number you can compute beats one you can't.

**Conflict** — Visionary/Skeptic/Logician say ship-to-market now; Critic says the product may not be ready to market at all. That's the real fault line: is lack of a feature the reason nobody's signed up, or have you just never asked anyone?

**Synthesis** — I side with the Skeptic and Logician over the Visionary's romance and the Critic's caution: with zero users, the binding constraint is *information*, and marketing is the only one of the two that produces measurable information this month. I reject building — it spends your scarcest asset (time before validation) on an unfalsifiable bet. I fold in the Creative's discipline: aim outreach at a specific, narrow prospect list, not broad noise.

**Recommendation** — Spend this month on direct outreach to get your first users, and let their reactions decide the next feature.

**What would flip this recommendation**
- You already have engaged users who are churning or blocked specifically by the missing feature.
- The product genuinely cannot be demoed or onboarded without that feature (it's table-stakes, not enhancement).
- You have prior evidence that marketing converts poorly *because* of that specific gap.

</details>

> To install a single skill, copy its entire directory into `~/.claude/skills/` so its references, scripts, and license come with it.

---

## 3. Understand auto-memory (5 min read, no install)

Claude Code automatically remembers things about you across conversations — who you are, how you work, what your projects are. It's the underrated killer feature.

Skim [`docs/02-memory-system.md`](docs/02-memory-system.md). Then in your next conversation just tell Claude: "I'm a <role>, mostly work on <project>, prefer <style>." It stores that automatically and uses it from then on.

---

**That's it. You're set up.**

Did this save you an afternoon of digging through docs? A ⭐ helps others find the kit.

---

## What else is in the repo (optional)

> Note: the two agents `legal-de` and `tax-de` are in German, because they cover German law and tax.

| What | For what |
|---|---|
| [`docs/01-getting-started.md`](docs/01-getting-started.md) | The mental model behind Claude Code (Settings vs CLAUDE.md vs Memory vs Skills vs Agents) |
| [`docs/04-the-daily-loop.md`](docs/04-the-daily-loop.md) | **How to drive Claude through real tasks** — explore → plan → code → commit, context discipline, verification, session handover |
| [`docs/03-skills-vs-agents.md`](docs/03-skills-vs-agents.md) | When skills, when agents — the most common mix-up |
| [`docs/05-self-healing-apps.md`](docs/05-self-healing-apps.md) | **Apps that repair themselves from their own usage** — synthetic user + fix agent, nightly, with hard safety guardrails |
| [`docs/06-linear-issues.md`](docs/06-linear-issues.md) | **Wire Claude to an issue tracker (Linear)** — file findings safely instead of fixing unattended; the gating pattern |
| [`docs/07-mcps.md`](docs/07-mcps.md) | **MCP overview** — the curated shortlist (Linear, Sentry, Supabase), one-line setup, pairing with self-heal |
| [`docs/08-third-party-accounts.md`](docs/08-third-party-accounts.md) | **Which third-party accounts you need for what** — sign-up links, free-tier status, minimal vs extended |
| [`docs/09-seo.md`](docs/09-seo.md) | **SEO with a measuring engine** — install the `claude-seo` plugin cleanly (`/seo audit <url>`), dodge the macOS Python-deps trap, and which fixes actually move rankings |
| [`docs/10-token-efficiency.md`](docs/10-token-efficiency.md) | **Token efficiency — what actually helps, what's hype** — why `CLAUDE.md` is the real lever, and how to measure any "70× fewer tokens" tool against your own repo in ten minutes instead of believing the benchmark |
| [Advanced setup](docs/11-advanced-setup.md) | Optional model roles for Claude, Codex, Gemini and Ollama, pricing and data boundaries, protected Gemini coding in a worktree and a Claude Pro-only starting point. |
| [Agent teams](docs/12-agent-teams.md) | **When more agents help, and when they just cost more** — team size, short-lived agents, a brief to copy, batched review, based on Anthropic's measurements and our own |
| [`docs/13-guardrails-and-review.md`](docs/13-guardrails-and-review.md) | **Guardrails, independent review, skill audit** — what the hook stops, how to switch rules off, how to brief the review agent |
| [`docs/14-kit-vs-ecc.md`](docs/14-kit-vs-ecc.md) | **This kit next to ECC** — what each does better, what we took over and what we left out |
| [`docs/15-skill-packs.md`](docs/15-skill-packs.md) | **Skill packs**: how the skills were chosen, the full list with sources and licenses |
| [`docs/16-code-mode.md`](docs/16-code-mode.md) | **Code Mode** for read-only tool workflows, with a measured comparison you can repeat |
| [`kit.py`](kit.py) | Installer for the skill packs |
| [`agents/legal-de.md`](agents/legal-de.md) + [`agents/tax-de.md`](agents/tax-de.md) | **Real German legal & tax research agents** as a worked example of how a domain agent is built (source discipline, disclaimer, workflow) |
| [`templates/memory/`](templates/memory/) | Example of what memory entries should look like |
| [`templates/desktop-launchers/`](templates/desktop-launchers/) | **Double-click launchers** for Mac (`.command`) + Windows (`.bat`) — Claude straight in skip-permissions mode |
| [`templates/upload-hardening/`](templates/upload-hardening/) | **Harden uploads** — strip EXIF/GPS from images before they reach storage (TypeScript, dependency-free, lossless) |
| [`install.sh`](install.sh) | One-command installer for everything above (`--yes`, `--packs design,web`, `--with-pro`, `--no-agents`, `--with-launcher`) |
| [`pro/skills/`](pro/skills/) | **Optional pro layer**: 6 bundled skills (`autoplan`, `spec`, `second-opinion`, `compliance`, `fal-ai`, `openai-image`) + 5 cloned obra skills |
| [`pro/self-heal/`](pro/self-heal/) | **Runnable self-healing**: synthetic Playwright user + fix-PR agent + launchd/cron template |

To install the German agents individually:
```bash
mkdir -p ~/.claude/agents
cp agents/legal-de.md agents/tax-de.md ~/.claude/agents/
```

---

## Pro layer (optional)

Heavier workflow skills, opt-in:

```bash
./install.sh --with-pro      # core + pro in one
# or pro only:
cd pro/skills && ./install-pro-skills.sh
```

- **Bundled** (in this repo, MIT):
  - `autoplan`, `spec` (gstack-derived) — planning through multi-lens review; vague idea → executable spec
  - `second-opinion` — second model adversarially reviews your code: OpenAI Codex when logged in, otherwise free & local via Ollama
  - `compliance` — quarterly audit pattern (Aikido + Supabase Advisors + Prowler)
  - `fal-ai`, `openai-image` — direct API access for marketing creative (BYO key)
- **Cloned** (obra/superpowers, MIT): `when-stuck`, `root-cause-tracing`, `inversion-exercise`, `dispatching-parallel-agents`, `subagent-driven-development`.

`autoplan`/`spec` call optional companion skills (frontend design, an independent reviewer = `second-opinion`) — if they're missing, that phase is cleanly skipped. Details: [`pro/skills/README.md`](pro/skills/README.md).

Also in the pro layer: [`pro/dreaming/`](pro/dreaming/) — a nightly memory curator that dedupes your auto-memory, finds stale entries and keeps the index in sync (launchd/cron template included).

---

## Self-Healing: apps that repair themselves from their usage (optional)

A nightly loop that finds real bugs in your apps and opens fix PRs — **without a single real user needed**, and with guardrails that stop anything from going live unattended.

```
  synthetic user       →   error capture         →   fix agent
  (clicks happy paths)     (monitor + run.mjs)       (Claude Code → PR)
```

- **Don't build a worse Sentry.** For real traffic: wire in a real error monitor.
- **The real lever is the synthetic user** — Playwright clicks the main flows every night, catches console/page errors, failed requests, HTTP 5xx.
- **The fix agent is yours:** dry-run by default, capped per run, **opens PRs, never merges**, sensitive repos (real customers/billing) are **issue-only**.

Setup in [`pro/self-heal/README.md`](pro/self-heal/README.md), the why in [`docs/05-self-healing-apps.md`](docs/05-self-healing-apps.md).

```bash
cd pro/self-heal && npm install && npx playwright install chromium
node synthetic/run.mjs            # findings to synthetic/reports/
node agent/fix.mjs                # DRY-RUN — only shows what it would fix
```

---

## MCPs: connect Claude to your real tools (optional)

[MCPs (Model Context Protocol servers)](https://modelcontextprotocol.io) are how Claude Code talks to the outside world — issue tracker, error monitor, DB, CRM. The curated shortlist that fits the rest of the kit:

```bash
claude mcp add --transport sse  linear   https://mcp.linear.app/sse      # safe landing for "found, don't fix yet"
claude mcp add --transport http sentry   https://mcp.sentry.dev/mcp      # real error monitor for self-heal
claude mcp add --transport http supabase https://mcp.supabase.com/mcp    # schema/SQL/logs, if your stack is Supabase
```

OAuth on first call, no API key in `.env`. Only add the ones that fit your stack. Details + gating pattern: [`docs/07-mcps.md`](docs/07-mcps.md) + [`docs/06-linear-issues.md`](docs/06-linear-issues.md).

---

## Desktop launcher: double-click instead of terminal (optional)

The desktop launchers start Claude Code with `--dangerously-skip-permissions`, bypassing tool permission prompts. Installation is opt-in. On macOS, use `--with-launcher` or accept the interactive prompt. Running `./install.sh --yes` by itself leaves the launcher uninstalled. On Windows, copy it manually.

**Mac:**
```bash
./install.sh --with-launcher
# creates ~/Desktop/start-claude.command, executable, done.
```

**Windows:**
```cmd
copy templates\desktop-launchers\start-claude.bat "%USERPROFILE%\Desktop\"
```

Details + troubleshooting: [`templates/desktop-launchers/README.md`](templates/desktop-launchers/README.md).

---

## Fact-checking (optional)

[claude-faktencheck](https://github.com/CommsConnectgmbh/claude-faktencheck) is a separate, free sister repo under the MIT license that only requires `python3`: the `/faktencheck` skill requires sources for claims and quotes them before evaluating them, while the `faktenpruefer` agent provides an independent review with fresh context.
The `paket-check` hook checks npm, PyPI, and crates.io before npm/pip/cargo installations to confirm that a package exists and is at least 30 days old; `beleg-stopp` stops when code has changed without being checked, or when success is claimed without verification.
This does not guarantee protection against hallucinations.

```bash
git clone https://github.com/CommsConnectgmbh/claude-faktencheck && cd claude-faktencheck && ./install.sh
```

Details: [claude-faktencheck](https://github.com/CommsConnectgmbh/claude-faktencheck).

---

## License

The starter kit is [MIT-licensed](LICENSE), with these CC BY-SA 4.0 exceptions:

- [`property-based-testing`](skills/property-based-testing/LICENSE), adapted from Trail of Bits. [Source and changes](skills/property-based-testing/QUELLE.txt)
- [`ki-floskeln-de`](skills/ki-floskeln-de/LICENSE), adapted from `humanizer-de` and Wikipedia contributor material. [Attribution and changes](skills/ki-floskeln-de/QUELLE.txt)

The skill packs are not part of this repository. Each skill keeps the license of its source, shown by `python3 kit.py info <skill>` and saved next to the installed copy.

The evidence rules in `code-reviewer` are adapted from ECC (MIT). [Source and changes](agents/QUELLE-code-reviewer.txt).

Bundled MIT skills retain their own notices. [`unlazy` by Leonxlnx](skills/unlazy/QUELLE.txt), [`grill` adapted from Matt Pocock](skills/grill/QUELLE.txt), and [`web-design-guidelines` adapted from Vercel Labs](skills/web-design-guidelines/QUELLE.txt).

---

Built by [Rainer Roloff](https://rainerroloff.de) — more projects around Claude Code and a "get in touch" at [rainerroloff.de](https://rainerroloff.de).
