# Skill packs

197 skills from 17 open-source projects, sorted into packs. They are not copied into this repository. [`kit.py`](../kit.py) fetches them from their original project when you install them.

## Use

```bash
python3 kit.py list                      # all packs
python3 kit.py list design               # the skills of one pack
python3 kit.py search animation
python3 kit.py info gestures             # source, license, what to know before installing
python3 kit.py install design            # a pack, or single skills by name
python3 kit.py --claude-dir ./.claude install web   # only for the project you are in
python3 kit.py status                    # ok, changed by you, update available
python3 kit.py update
python3 kit.py remove design
```

Start a new Claude Code session afterwards. You need `python3` (3.9 or newer) and internet access. Tested on macOS, in CI on Linux, not on Windows.

**How many?** Every installed skill adds its name and description to every session. The line "description characters" in `kit.py list` shows how much. Take the topics you work on, and put packs that only one project needs into that project with `--claude-dir ./.claude`.

## What happens when you install

1. `kit.py` downloads the source from GitHub at the exact commit written in [`catalog.json`](../catalog/catalog.json).
2. It computes a checksum over all files of the skill. If it differs from the catalogue, nothing is installed.
3. Your own skill with the same name stays. With `--replace` it is moved to `~/.claude/backups/` first.
4. The license of the source is saved next to the skill, together with `KIT-SOURCE.json`, which says where it came from.

`kit.py` itself never runs code from a skill. Claude can run the scripts of a skill later, when you use it, like any other command.

## How the skills were chosen

We went through 28 public collections with 3,246 skill folders and shortlisted 408. Claude reviewers, separate from the one who made the shortlist, judged each one against the same written rules. Every skill that stayed was read in full, including reference files and scripts. Large data tables and fonts were checked by structure. 211 of the 408 did not make it. Reasons, most frequent first:

- A strong model does it anyway, or the text is a general tutorial
- Another skill does the same job better
- It depends on files or skills that are not part of its folder
- It is wrong or out of date in places that matter
- It steers you to a sponsor, or tells Claude to fetch and follow instructions from a vendor's website

This was a careful reading by AI reviewers with spot checks, and not a security audit by people. Read a skill before you use it for something important. Found a mistake? [Open an issue](https://github.com/CommsConnectgmbh/claude-starter-kit/issues).

## The packs

### Planning and engineering (`engineering`, 26)

Plan, design, split and finish larger changes. 5,529 description characters.

| Skill | What it does | Good to know | Source |
|---|---|---|---|
| `agents-md` | Creates and trims AGENTS.md or CLAUDE.md files for a repository. |  | [getsentry](https://github.com/getsentry/skills/tree/c6bfe453920f579a497019f3b03e8adbf182c32d/skills/agents-md) |
| `brainstorming` | Asks what you want first, proposes approaches, then writes an approved design document. | Optional visual page pings primeradiant.com unless telemetry is disabled. Commits the design doc locally and hands off to superpowers:writing-plans. | [obra](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/brainstorming) |
| `codebase-design` | Teaches design vocabulary for deep modules, clear interfaces and testable code. |  | [mattpocock](https://github.com/mattpocock/skills/tree/349eb107553f051004ac8fb48323ba4e0e804193/skills/engineering/codebase-design) |
| `contract-first` | Keeps frontend and backend aligned through one authoritative API contract. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/contract-first) |
| `differential-review` | Reviews a pull request or diff for security risk and writes a report. | May check out a baseline commit without checking for uncommitted work. Reports may land on your Desktop. Mentions components that are not included. | [trailofbits](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/differential-review/skills/differential-review) |
| `domain-modeling` | Builds a project glossary and records design decisions as you work. | Creates and updates GLOSSARY.md and docs/adr/ without asking. Its format file tells the agent to delete superseded decision records. | [mattpocock](https://github.com/mattpocock/skills/tree/349eb107553f051004ac8fb48323ba4e0e804193/skills/engineering/domain-modeling) |
| `executing-plans` | Carries out a written plan task by task in one session, with a progress file. | Mentions test-driven-development, systematic-debugging and verification-before-completion. The kit core covers these with tdd, debuggen and verifizieren. | [obra](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/executing-plans) |
| `finishing-a-development-branch` | Runs tests, offers merge, pull request or keep, and cleans up worktrees. | After you pick an option it merges and deletes the branch, or pushes to origin and opens a pull request. Nothing is pushed before your choice. | [obra](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/finishing-a-development-branch) |
| `improve-codebase-architecture` | Scans a codebase for refactors that make modules deeper and easier to test. | Opens an HTML report in your browser that loads Tailwind and Mermaid from CDNs. Edits GLOSSARY.md. Calls a grilling skill, for which the core has grill. | [mattpocock](https://github.com/mattpocock/skills/tree/349eb107553f051004ac8fb48323ba4e0e804193/skills/engineering/improve-codebase-architecture) |
| `iterate-pr` | Fixes failing CI checks and review comments on a pull request until checks pass. | Commits and pushes fixes to the PR branch without confirming each push, and can post replies to review threads. | [getsentry](https://github.com/getsentry/skills/tree/c6bfe453920f579a497019f3b03e8adbf182c32d/skills/iterate-pr) |
| `mcp-builder` | Guides you in building and evaluating an MCP server in TypeScript or Python. | Downloads docs and runs npx codemod@latest. Its evaluation script sends data to the Anthropic API and needs an API key. | [anthropics](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/mcp-builder) |
| `mcp-dependency-review` | Checks MCP config files for unpinned or changeable package versions. | Static review only; it never runs the configured servers. | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/mcp-dependency-review) |
| `mutation-testing` | Sets up mutation testing and turns surviving mutants into found test gaps. | Runs your tests once per mutant, so runs can be long. Writes a report and edits mewt.toml. Mentions skills that are not included. | [trailofbits](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/mutation-testing/skills/mutation-testing) |
| `pr-writer` | Writes concise pull request titles and descriptions for reviewers. | Creates draft PRs, and rewrites the title and body of an open PR after new commits even if not asked. Uses Sentry title conventions. | [getsentry](https://github.com/getsentry/skills/tree/c6bfe453920f579a497019f3b03e8adbf182c32d/skills/pr-writer) |
| `prompt-caching-strategy` | Restructures LLM prompts so cached prefixes are reused and cost drops. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/prompt-caching-strategy) |
| `prototype` | Builds a throwaway prototype to answer a design question. | Commits the prototype to a throwaway branch. The UI variant adds a switcher to a real page, which you must remove afterwards. | [mattpocock](https://github.com/mattpocock/skills/tree/349eb107553f051004ac8fb48323ba4e0e804193/skills/engineering/prototype) |
| `requesting-code-review` | Sends a finished change to a fresh reviewer with a ready-made brief. |  | [obra](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/requesting-code-review) |
| `retro` | Reviews a coding session and suggests changes to your agent setup. | Reads session logs from anywhere on your machine, which can hold private data. It only suggests changes and edits nothing. | [mattpocock](https://github.com/mattpocock/skills/tree/349eb107553f051004ac8fb48323ba4e0e804193/skills/engineering/retro) |
| `skill-creator` | Helps create, test and tune new skills with evals and a review viewer. | Run it in its own project folder, not your home folder. It starts up to 30 parallel claude -p runs without permission limits; its viewer stops any process on port 3117. | [anthropics](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator) |
| `subagent-driven-development` | Runs a plan task by task with fresh subagents and a review after each task. | Runs the whole plan without pausing, except for destructive or security steps. Deletes its .superpowers/sdd workspace after a clean review. | [obra](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/subagent-driven-development) |
| `to-tickets` | Splits a plan into small end-to-end tickets with dependencies. | Built for the author's tracker setup skill; without it only local files work. Creates tracker issues only after you approve the breakdown. | [mattpocock](https://github.com/mattpocock/skills/tree/349eb107553f051004ac8fb48323ba4e0e804193/skills/engineering/to-tickets) |
| `using-git-worktrees` | Sets up an isolated git worktree before you start feature work. | Automatically runs npm install, cargo build, pip install or go mod download, so it runs project code and downloads packages. May edit .gitignore and commit. | [obra](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/using-git-worktrees) |
| `webapp-testing` | Tests local web apps with Playwright scripts and managed dev servers. | Install downloads Chromium. Example scripts use a fixed output path and need editing for local use. | [anthropics](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/webapp-testing) |
| `writing-for-agents` | Explains how to write skills and AGENTS.md files that agents follow reliably. |  | [mattpocock](https://github.com/mattpocock/skills/tree/349eb107553f051004ac8fb48323ba4e0e804193/skills/productivity/writing-for-agents) |
| `writing-plans` | Turns a spec into small, testable tasks with exact files and signatures. | Saves plans to docs/superpowers/plans. The plan is then carried out with executing-plans or subagent-driven-development from this pack. | [obra](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-plans) |
| `writing-skills` | Guides you in writing and testing your own skills so agents follow them. | Ends with a checklist step to push to a fork and open a pull request, which needs your consent. Links one file that is not included. Builds on the idea of tdd. | [obra](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills) |

### Web frontends (`web`, 8)

React, Angular, Vue, Nuxt, Vite, translations and speed. 2,074 description characters.

| Skill | What it does | Good to know | Source |
|---|---|---|---|
| `angular-developer` | Guides Angular code with signals, forms, routing and a build check. | Creates projects with npx @angular/cli@latest, which downloads the newest CLI each time, and suggests an npx-run Angular MCP server. | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/angular-developer) |
| `i18n-sync` | Translates and syncs JSON locale files based on how each string is used. | Your source strings go to your AI model provider, so this is not private or offline. | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/i18n-sync) |
| `nuxt4-patterns` | Gives Nuxt 4 rules for hydration, data fetching and route rules. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/nuxt4-patterns) |
| `react-performance` | Gives prioritized React and Next.js performance rules with fix examples. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/react-performance) |
| `tailwind-design-system` | Sets up Tailwind v4 design tokens and components. | Written for Tailwind v4, but some examples still use older class names. Some details may be out of date, check the current docs. | [wshobson](https://github.com/wshobson/agents/tree/ec7a90c03fcb6a453bf79e14de611b23d04c1c53/plugins/frontend-mobile-development/skills/tailwind-design-system) |
| `vite-patterns` | Helps with Vite config, env vars, proxy setup and build troubleshooting. | Targets Vite 8 option names; older Vite projects use different ones. | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/vite-patterns) |
| `vue-patterns` | Gives Vue 3 Composition API rules, including Vue 3.5 features and anti-patterns. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/vue-patterns) |
| `web-perf` | Audits page speed and Core Web Vitals using Chrome DevTools. | Needs the chrome-devtools MCP server, started with npx chrome-devtools-mcp@latest. A reference may file a public GitHub issue only after you approve. | [cloudflare](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/web-perf) |

### Backend and databases (`backend-data`, 11)

Postgres, MySQL, Prisma, migrations, operations. 4,341 description characters.

| Skill | What it does | Good to know | Source |
|---|---|---|---|
| `database-migrations` | Teaches safe schema-change patterns for zero-downtime database migrations. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/database-migrations) |
| `kubernetes-patterns` | Shows Kubernetes manifest patterns and kubectl debugging for common pod failures. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/kubernetes-patterns) |
| `metric-reconciliation` | Explains why two reports show different numbers and checks that the gap adds up. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/metric-reconciliation) |
| `mysql-patterns` | Guides MySQL and MariaDB schema, query, transaction and connection pool work. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/mysql-patterns) |
| `postgresql-table-design` | Guides PostgreSQL schema design: types, keys, constraints, indexes and partitioning. |  | [wshobson](https://github.com/wshobson/agents/tree/ec7a90c03fcb6a453bf79e14de611b23d04c1c53/plugins/database-design/skills/postgresql-table-design) |
| `postmortem-writing` | Helps write blameless incident postmortems with timelines, causes and action items. |  | [wshobson](https://github.com/wshobson/agents/tree/ec7a90c03fcb6a453bf79e14de611b23d04c1c53/plugins/incident-response/skills/postmortem-writing) |
| `prisma-patterns` | Shows Prisma ORM patterns and pitfalls for TypeScript backends. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/prisma-patterns) |
| `slo-implementation` | Helps define SLIs, SLOs, error budgets and burn-rate alerts. |  | [wshobson](https://github.com/wshobson/agents/tree/ec7a90c03fcb6a453bf79e14de611b23d04c1c53/plugins/observability-monitoring/skills/slo-implementation) |
| `supabase` | Covers Supabase Postgres, Auth, row-level security and migrations safely. | Tells the agent to fetch Supabase docs and may file a GitHub issue, only after asking. MCP use needs a Supabase account. | [supabase](https://github.com/supabase/agent-skills/tree/c9be0e931b7930f7d02126d04774d904c381e7d7/skills/supabase) |
| `supabase-postgres-best-practices` | Gives Postgres performance and schema rules with good and bad SQL examples. |  | [supabase](https://github.com/supabase/agent-skills/tree/c9be0e931b7930f7d02126d04774d904c381e7d7/skills/supabase-postgres-best-practices) |
| `terraform-patterns` | Guides safe Terraform or OpenTofu layout, state, modules and plan/apply workflow. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/terraform-patterns) |

### Programming languages (`languages`, 13)

Go, Rust, Kotlin, C++, Rails, Django, TypeScript. 3,498 description characters.

| Skill | What it does | Good to know | Source |
|---|---|---|---|
| `cpp-testing` | Writing and debugging C++ tests with GoogleTest, CTest and sanitizers. | The CMake example downloads GoogleTest without a checksum. | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/cpp-testing) |
| `django-access-review` | Finds Django authorization gaps where one user can reach another user's data. |  | [getsentry](https://github.com/getsentry/skills/tree/c6bfe453920f579a497019f3b03e8adbf182c32d/skills/django-access-review) |
| `django-perf-review` | Reviews Django code for proven performance problems such as N+1 queries. |  | [getsentry](https://github.com/getsentry/skills/tree/c6bfe453920f579a497019f3b03e8adbf182c32d/skills/django-perf-review) |
| `golang-patterns` | Idiomatic Go conventions for errors, concurrency, interfaces and package layout. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/golang-patterns) |
| `kotlin-coroutines-flows` | Coroutine and Flow patterns for Android and Kotlin Multiplatform, including testing. | Says Dispatchers.IO is JVM only, newer versions also have it on native targets. | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/kotlin-coroutines-flows) |
| `kotlin-patterns` | Idiomatic Kotlin: null safety, sealed classes, coroutines, delegation and DSLs. | The runCatching example in a suspend function also swallows cancellation. | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/kotlin-patterns) |
| `modern-cpp` | Modernize C++ with current idioms and security hardening flags. |  | [trailofbits](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/modern-cpp/skills/modern-cpp) |
| `python-anti-patterns` | Lists common Python mistakes to review code against. |  | [wshobson](https://github.com/wshobson/agents/tree/ec7a90c03fcb6a453bf79e14de611b23d04c1c53/plugins/python-development/skills/python-anti-patterns) |
| `rails-patterns` | Rails 8 patterns: skinny controllers, service objects, Hotwire and background jobs. | Mentions a rules file that is not included. The skill works without it. | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/rails-patterns) |
| `rails-security` | Rails security guide: auth, strong parameters, SQL injection, XSS, uploads. | Mentions a rules file that is not included. The skill works without it. | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/rails-security) |
| `rust-patterns` | Idiomatic Rust: ownership, error handling, traits, enums and iterators. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/rust-patterns) |
| `springboot-security` | Security checklist for Spring Boot auth, CSRF, CORS, headers and dependencies. | Sketches, not finished code: the JWT filter does not handle invalid tokens and the rate limiter is wrong behind a proxy. | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/springboot-security) |
| `typescript-patterns` | Strict TypeScript habits: type design, narrowing, error handling and async patterns. | Mentions rules files that are not included. The skill works without them. | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/typescript-patterns) |

### Mobile apps (`mobile`, 27)

Expo, React Native, Swift, Flutter, store releases. 10,721 description characters.

| Skill | What it does | Good to know | Source |
|---|---|---|---|
| `eas-app-stores` | Builds and submits iOS and Android apps to TestFlight and the app stores with EAS. | Submits your app to the stores. Cloud builds are billed. Runs npx eas-cli@latest, so the version is not fixed. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/eas-app-stores) |
| `eas-hosting` | Deploys Expo web apps and API routes to EAS Hosting and helps write API routes. | Production deploys go live and are billed by plan. An example passes a secret on the command line. Some details may be out of date. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/eas-hosting) |
| `eas-observe` | Adds and queries EAS Observe performance monitoring in Expo apps. | Adds an SDK that sends app telemetry (startup, errors, crashes, network hosts) from users' devices to Expo. Docs differ on free-plan access. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/eas-observe) |
| `eas-simulator` | Runs, drives and inspects apps on cloud iOS simulators and Android emulators. | Needs a paid EAS plan. Runs npx tools without fixed versions, and one mode opens a public Metro tunnel. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/eas-simulator) |
| `eas-update` | Sets up and publishes over-the-air JavaScript updates and debugs missing updates. | Publishing to production changes the live app for your users. Pre-approves npx eas-cli and @expo/agent-cli without a fixed version. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/eas-update) |
| `eas-update-insights` | Checks the health and adoption of published EAS Updates. | Needs an Expo account; EAS Update is paid with free-tier limits. Pre-approves any arguments to npx eas-cli. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/eas-update-insights) |
| `eas-workflows` | Writes and validates EAS CI/CD workflow YAML files for Expo projects. | Fetches the live schema from api.expo.dev and GitHub main on every use. Pre-approves unrestricted file writes and node. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/eas-workflows) |
| `expo-animation` | Builds smooth, device-ready animations in Expo with Reanimated and gestures. | Needs Reanimated 4, Gesture Handler and haptics. Based on MIT-licensed work by Emil Kowalski, so keep the LICENSE file. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-animation) |
| `expo-app-clip` | Adds an iOS App Clip to an Expo app. | Runs bunx tools that act on your Apple Developer and App Store Connect accounts; paid accounts needed. Examples contain another app's IDs, so replace them. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-app-clip) |
| `expo-brownfield` | Embeds Expo and React Native screens in an existing native iOS or Android app. | Runs npx @expo/agent-cli@latest without a fixed version. Never run prebuild in a hand-maintained native host. Some details may be out of date. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-brownfield) |
| `expo-data-fetching` | Helps implement and debug networking and caching in Expo apps. |  | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-data-fetching) |
| `expo-design-system` | Creates design tokens and consistent reusable components in an Expo app. | Assumes the sibling Expo skills native-ui, project-structure, data-fetching and animation. Its styling advice differs from expo-native-ui. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-design-system) |
| `expo-dev-client` | Builds and installs Expo development clients locally or through TestFlight. | Local builds are free. Cloud builds and TestFlight use EAS build minutes and need a paid Apple Developer account. Runs npx @latest tools. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-dev-client) |
| `expo-dom` | Runs web React components inside native Expo apps using DOM components. |  | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-dom) |
| `expo-examples` | Finds and adapts Expo's official examples for Stripe, Clerk, Supabase and more. | Pre-approves git clone of any URL and npx degit. Copies examples to /tmp/expo-ref and needs network access to GitHub. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-examples) |
| `expo-module` | Writes native Expo modules and views in Swift and Kotlin. | Scaffolding runs npx create-expo-module@latest, which downloads the newest version each time. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-module) |
| `expo-native-ui` | Builds native-feeling Expo screens that follow Apple design conventions. | Some rules may be out of date, so check the current docs. Examples use npx @latest and --legacy-peer-deps. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-native-ui) |
| `expo-overview` | Picks the right Expo or EAS skill for a task. | Only useful with the other expo and eas skills installed. Can run agents:setup, which writes to your home folder and installs plugins, after asking. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-overview) |
| `expo-project-structure` | Lays out folders for a new Expo Router project. |  | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-project-structure) |
| `expo-router` | Sets up navigation and routes with Expo Router. | Some details may be out of date, check the current docs. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-router) |
| `expo-ui` | Uses native SwiftUI and Jetpack Compose components in Expo through @expo/ui. | Pre-approves any subcommand of npx @expo/agent-cli@latest. The universal layer needs SDK 56 or newer. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-ui) |
| `expo-upgrade` | Upgrades the Expo SDK version and migrates deprecated packages. | Changes your dependencies and runs npx @expo/agent-cli@latest. Some details may be out of date, check the current docs. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-upgrade) |
| `expo-web-to-native` | Migrates an existing React web app to native iOS and Android with Expo. | Tells the agent to install global npm packages (agent-browser, which downloads Chrome, and @swmansion/argent) and to run long unattended migration loops. | [expo](https://github.com/expo/skills/tree/759923e0f388dbdab41d014a47fbf87a74bf6621/plugins/expo/skills/expo-web-to-native) |
| `flutter-dart-code-review` | Gives a checklist for reviewing Flutter and Dart code. |  | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/flutter-dart-code-review) |
| `mobile-native` | Makes a web app feel native on phones with small CSS and meta fixes. | Contains a link to aiforui.dev and tells the agent to open its reply with a fixed greeting when run alone. | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/mobile-native) |
| `swiftui-pro` | Reviews SwiftUI code for modern API use, accessibility and performance problems. | Rules assume the newest toolchain (iOS 27, Xcode 27, Swift 6.4), so check your project's deployment target. | [twostraws](https://github.com/twostraws/SwiftUI-Agent-Skill/tree/f2920b63995263f57b3e198674e89a602efba6d2/swiftui-pro) |
| `write-swift` | Writes modern Swift with correct concurrency, value types and testing. |  | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/write-swift) |

### Design and motion (`design`, 15)

Interface polish, animation, visual assets. 6,685 description characters.

| Skill | What it does | Good to know | Source |
|---|---|---|---|
| `algorithmic-art` | Creates interactive generative art with p5.js. | The result loads p5.js and fonts from the internet and uses Anthropic colours unless you say otherwise. | [anthropics](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/algorithmic-art) |
| `animate` | Builds one animation by deciding whether, why, which tool, curve and duration. | Examples assume React. | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/animate) |
| `animation-performance` | Finds why an animation drops frames and fixes it. |  | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/animation-performance) |
| `break-ui` | Feeds worst-case data into your UI and reports what breaks and how to fix it. | Adds test data and a development switch to your project. | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/break-ui) |
| `canvas-design` | Creates original posters and static visual art as PNG or PDF. | Brings about 5 MB of fonts. Claude needs a tool such as Pillow or reportlab to draw the file. | [anthropics](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/canvas-design) |
| `choreograph` | Coordinates staggered and grouped animations so they read as one motion. | Examples assume React and the Motion library, one also needs react-use-measure. | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/choreograph) |
| `emil-design-eng` | Reviews and builds UI component details like animation timing, press states and hover polish. |  | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/emil-design-eng) |
| `fix-layout-shift` | Finds and fixes content that jumps while a page loads or updates. | Installs playwright-core in your project, downloads ffmpeg and records videos of your pages. Use test data for pages behind a login. | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/fix-layout-shift) |
| `gestures` | Builds drag, swipe and bottom-sheet interactions that feel physical and can be interrupted. | Recommends Base UI or Vaul and assumes React. | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/gestures) |
| `improve-animations` | Audits all animations in a project and writes fix plans for other agents. | Writes plans into your project. Its execute step needs review-animations from this pack. | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/improve-animations) |
| `learn-taste` | Saves your design corrections as lasting rules for future sessions. | Runs only when you call it. Can read earlier sessions if you name them and proposes rules for your project files. | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/learn-taste) |
| `pick-ui-library` | Recommends one library for a frontend task from a curated list. | A personal list by the author that includes their own library. Assumes React. | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/pick-ui-library) |
| `review-animations` | Reviews animation code in a change against a strict craft checklist. | Runs only when you call it. | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/review-animations) |
| `ui-research` | Researches how the best apps solve a UI problem and recommends exact values. | Needs web access, works best with a browser tool, and saves screenshots outside the project. | [emilkowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/ui-research) |
| `ui-ux-pro-max` | Looks up styles, palettes, fonts and UX rules and builds a design system. | Needs Python 3. With --persist it writes a design-system folder into your project. | [nextlevelbuilder](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/babcba7506f82f64221d38b2899698dcd046bced/.claude/skills/ui-ux-pro-max) |

### Marketing (`marketing`, 36)

SEO, copy, campaigns, pricing, launch. 12,824 description characters.

| Skill | What it does | Good to know | Source |
|---|---|---|---|
| `ab-testing` | Designs A/B tests: hypothesis, sample size, metrics and reading results. |  | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/ab-testing) |
| `ad-creative` | Generates and iterates ad copy and visuals from real performance data. | Recommends Magister (made by the author). Needs the repo's tools folder and sibling skills. A reference clones a git repo and runs npx create-video@latest. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/ad-creative) |
| `ads` | Plans and fixes paid ads on Google, Meta and LinkedIn, separating facts from hypotheses. | Recommends AdPlug and Ploy, disclosed sponsors of the project, and Magister, made by the author. Suggests connectors that can change live ad accounts. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/ads) |
| `ai-seo` | Audits and improves visibility in AI search answers and checks AI crawler access. | Recommends Omnia and Ploy (disclosed sponsors) and Magister (the author's). Runs npx is-agentic and afdocs without fixed versions; a script can fetch your URL as a crawler. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/ai-seo) |
| `analytics` | Designs analytics tracking plans and GA4 and GTM setups with clean event names. | Recommends Magister (made by the author), plus Supermetrics and Coupler. Some GA4 details may be out of date, check the current docs. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/analytics) |
| `aso` | Audits and scores an app store listing and suggests improvements. | Can use the App Store Connect CLI with your signed-in account, told to run read-only. Benchmarks come from third-party vendors. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/aso) |
| `attribution` | Reconciles marketing attribution sources and sets up first-party tracking. | Example assumes PostHog and SavvyCal. Recommends RB2B visitor identification and cross-domain IDs without a GDPR or ePrivacy note. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/attribution) |
| `churn-prevention` | Designs cancel flows, early-warning signals and failed-payment recovery. | Benchmarks have no sources. Check current ROSCA and FTC click-to-cancel rules yourself. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/churn-prevention) |
| `co-marketing` | Finds co-marketing partners and plans joint campaigns and outreach. | Links Introw, Crossbeam and PartnerStack guides in the author's repo. Partnership statistics come from the author's own book without sources. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/co-marketing) |
| `cold-email` | Writes and tests cold outreach emails with sending setup and deliverability advice. | Recommends Truelist (owned by the author) and LinkedIn tools that it says break LinkedIn's terms. Check the law first: in Germany cold email usually needs prior consent. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/cold-email) |
| `competitor-profiling` | Builds dated competitor profiles from site scrapes and SEO data, separating fact from guesses. | Works best with paid Firecrawl and DataForSEO MCP accounts, with fallbacks. Scrapes competitor and review sites and saves raw data in competitor-profiles/. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/competitor-profiling) |
| `competitors` | Plans and writes comparison and alternative pages against competitors. |  | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/competitors) |
| `content-strategy` | Plans a content strategy with pillars, topics, priorities and a calendar. |  | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/content-strategy) |
| `copy-editing` | Edits existing marketing copy in structured passes and scores it. |  | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/copy-editing) |
| `copywriting` | Writes marketing page copy after diagnosing the situation, avoiding AI-sounding phrasing. | Quotes figures from the author's book Founding Marketing without sources, and suggests a third-party design skills library. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/copywriting) |
| `cro` | Reviews pages for conversion problems and suggests experiments. |  | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/cro) |
| `customer-research` | Analyzes customer research, online discussions and interviews into personas. | Gives paid SparkToro its own section and links a ScrapeCreators guide from the author's repo. Mining Reddit and review sites may breach their terms. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/customer-research) |
| `emails` | Designs and fixes lifecycle email sequences. | Tool table lists AXL, a disclosed sponsor of the project, beside Customer.io, Mailchimp, Resend, SendGrid and Kit. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/emails) |
| `free-tools` | Plans and scores free tools like calculators as a lead and SEO channel. |  | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/free-tools) |
| `influencer-marketing` | Plans influencer and ambassador programs: vetting, deals, disclosure and measurement. | Includes a Telegram reference contributed by vendor TGScope and points to SparkToro via the author's tool registry. Names two skills that are not included. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/influencer-marketing) |
| `launch` | Plans a product launch with a readiness check, channels and a checklist. | Recommends Introw (guide in the author's repo) and Ploy (disclosed sponsor). Reads the project's git log but only drafts. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/launch) |
| `lead-magnets` | Chooses and plans lead magnets matched to buyer stage. |  | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/lead-magnets) |
| `marketing-plan` | Builds a full marketing plan from an assessment of current state and goals. | Writes plans to ~/marketing-plans/ in your home folder and pushes to a private GitHub repo only after sign-off. Mentions marketing-ideas, which is not in this pack. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/marketing-plan) |
| `offers` | Designs and critiques product offers using a value equation and a diagnostic loop. | Churn and lift numbers have no sources. Refund-guarantee templates have no EU consumer-law note. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/offers) |
| `onboarding` | Designs onboarding flows and activation measurement for new users. |  | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/onboarding) |
| `paywalls` | Designs upgrade screens and paywalls, including for mobile subscription apps. |  | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/paywalls) |
| `pricing` | Sets and improves pricing: value metric, tiers, price changes and pricing pages. |  | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/pricing) |
| `product-marketing` | Interviews you and saves a product and audience context file that other skills reuse. | Writes .agents/product-marketing.md (or .agents/brands/) into your project. Other skills in this collection expect that file. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/product-marketing) |
| `programmatic-seo` | Plans template-driven SEO pages at scale and checks them for thin content. | Recommends Ploy, a disclosed sponsor of the project, and says to name an alternative too. Also mentions that partner's own Ploybook. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/programmatic-seo) |
| `referrals` | Designs referral and affiliate programs and review-collection flows. | Tool table links the author's guides for Rewardful, Tolt, Introw, PartnerStack and Dub, with Introw highlighted. Some numbers have no sources. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/referrals) |
| `reverse-engineer-marketing` | Reverse-engineers how a company grew using public data and computed numbers. | Script calls public APIs and may read optional API keys from your environment. Can sign up to competitors if you approve. Recommends Magister, made by the author. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/reverse-engineer-marketing) |
| `sales-enablement` | Creates sales decks, battle cards, objection handling and playbooks. | Links an Introw guide from the author's repo and a third-party design skills library. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/sales-enablement) |
| `schema` | Writes and validates schema.org JSON-LD and warns about retired Google rich results. |  | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/schema) |
| `seo-audit` | Audits a site for technical, on-page and content SEO problems. | Recommends Magister (made by the author), Firecrawl (sends audited URLs to a hosted API) and SEOmator. Falls back to npx lighthouse without a fixed version. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/seo-audit) |
| `site-architecture` | Plans site structure, URLs, navigation and internal links, with a sitemap diagram. | Platform table recommends Ploy, a disclosed sponsor of the project. Platform details are dated October 2026. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/site-architecture) |
| `sms` | Plans compliant SMS and WhatsApp campaigns and writes message sequences. | Centred on US law and says it is not legal advice. Platform tables link to the author's guides and highlight AudienceTap. | [coreyhaines31](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/sms) |

### Sales (`sales`, 29)

Research, outreach, deal reviews, forecasts. 9,825 description characters.

| Skill | What it does | Good to know | Source |
|---|---|---|---|
| `account-context` | Summarizes everything known about one customer account. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/account-context) |
| `account-plan` | Builds a strategic account plan for one customer. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/account-plan) |
| `account-research` | Researches a target company against your ideal customer profile. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/account-research) |
| `account-tiering` | Ranks your accounts by fit so you know where to focus. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/account-tiering) |
| `call-prep` | Prepares a brief and questions before a customer call. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/call-prep) |
| `call-summary` | Turns call notes into a follow-up email and CRM updates. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/call-summary) |
| `close-plan` | Builds a business case and mutual action plan for a deal. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/close-plan) |
| `competitive-intelligence` | Builds competitor battlecards and win and loss patterns. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/competitive-intelligence) |
| `create-an-asset` | Builds a one-pager or deck from your own material. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/create-an-asset) |
| `crm-hygiene-check` | Audits deals for missing fields and stale dates. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/crm-hygiene-check) |
| `customer-health` | Rates a customer's health and prepares a business review agenda. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/customer-health) |
| `customer-voice` | Pulls customer quotes on a topic from calls and emails. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/customer-voice) |
| `daily-briefing` | Gives a morning rundown of meetings, deals and emails. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/daily-briefing) |
| `deal-review` | Scores one deal's health and lists risks and next actions. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/deal-review) |
| `deal-signals` | Flags deals that went quiet or changed since the last export. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/deal-signals) |
| `deal-slip-scenario` | Shows how a slipped deal changes your number. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/deal-slip-scenario) |
| `draft-outreach` | Drafts personalized outreach emails for a prospect. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. It can read sent mail to copy your voice and add contacts to a sequence when asked. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/draft-outreach) |
| `end-of-day` | Closes out the sales day with calls, CRM updates and tomorrow's top three. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/end-of-day) |
| `expansion-whitespace` | Finds upsell and cross-sell gaps in an account. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/expansion-whitespace) |
| `forecast` | Turns a pipeline export into a forecast call narrative. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/forecast) |
| `handle-objection` | Helps you respond to a customer objection or competitor threat. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/handle-objection) |
| `inbox-sweep` | Sorts unread customer emails and drafts replies. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. It may read 30 to 40 recent sent emails to learn your style. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/inbox-sweep) |
| `lead-triage` | Scores and prioritizes inbound sales leads. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/lead-triage) |
| `pipeline-review` | Checks pipeline coverage, aging and at-risk deals. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/pipeline-review) |
| `renewal-radar` | Lists upcoming renewals with risk and uplift. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/renewal-radar) |
| `rep-context` | Prepares a manager for a one-on-one with a sales rep. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/rep-context) |
| `stakeholder-map` | Maps the people in a deal and shows who is missing. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/stakeholder-map) |
| `team-pipeline` | Rolls a team's pipeline up by rep and stage. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/team-pipeline) |
| `win-loss-review` | Finds patterns in why deals are won or lost. | Works with pasted text or exports. Connected CRM, mail or call tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/sales/skills/win-loss-review) |

### Business and support (`business`, 12)

Contracts, hiring, customers, support tickets, market research. 5,358 description characters.

| Skill | What it does | Good to know | Source |
|---|---|---|---|
| `contract-review` | Reads a contract, flags risky terms in plain English and produces a redline. | Defaults follow US and common law, not German law, and it is not legal advice. Some linked shared files are missing when installed alone. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/small-business/skills/contract-review) |
| `customer-escalation` | Packages a support issue into an escalation brief. | Works with pasted text. Connected support, CRM or chat tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/customer-support/skills/customer-escalation) |
| `hiring-screener` | Scores applicants against a rubric from the job post and drafts replies. | Handles applicants' personal data. Fairness text assumes US law, not German AGG. Some linked shared files and hand-off skills are not included. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/small-business/skills/hiring-screener) |
| `job-post-builder` | Writes a job post, interview guide and offer letter from role details. | Offer-letter template defaults to US terms such as at-will and 401(k). The DocuSign step needs a signed-in browser and stops at a draft. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/small-business/skills/job-post-builder) |
| `kb-article` | Drafts a knowledge base article from a resolved ticket. | Works with pasted text. Connected support, CRM or chat tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/customer-support/skills/kb-article) |
| `lead-finder` | Builds a ranked prospect list from your best existing customers. | Builds lists of named people from web and LinkedIn research, so EU data protection rules for B2B marketing apply. Apollo and Clay use metered credits. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/small-business/skills/lead-finder) |
| `market-research` | Researches markets and competitors and writes sourced, decision-ready summaries. | Needs web search or fetch access. Can use a firecrawl MCP server from the ECC repo, with WebFetch as a fallback. | [affaan-m](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db/skills/market-research) |
| `seo-ai-visibility` | Audits a website for findability in search and AI assistants. | Optional Wix or Shopify writes need those connectors and your approval. Examples are US-based. Some linked shared files are missing when installed alone. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/small-business/skills/seo-ai-visibility) |
| `startup-metrics-framework` | Defines and benchmarks startup unit economics and growth metrics. | Benchmarks such as LTV:CAC above 3 are rules of thumb without sources. | [wshobson](https://github.com/wshobson/agents/tree/ec7a90c03fcb6a453bf79e14de611b23d04c1c53/plugins/startup-business-analyst/skills/startup-metrics-framework) |
| `teach` | Teaches you a topic across sessions in a local workspace. | Creates MISSION.md, RESOURCES.md, NOTES.md and lesson folders in the current folder, and needs web access to find sources. Manual invocation only. | [mattpocock](https://github.com/mattpocock/skills/tree/349eb107553f051004ac8fb48323ba4e0e804193/skills/productivity/teach) |
| `ticket-triage` | Categorizes and prioritizes a support ticket. | Works with pasted text. Connected support, CRM or chat tools add live data. | [anthropics](https://github.com/anthropics/knowledge-work-plugins/tree/8c4d3998a134409430a7596fff7167de6260ed16/customer-support/skills/ticket-triage) |
| `to-questionnaire` | Turns a decision you cannot make alone into a questionnaire. |  | [mattpocock](https://github.com/mattpocock/skills/tree/349eb107553f051004ac8fb48323ba4e0e804193/skills/productivity/to-questionnaire) |

### Security (`security`, 9)

Audit your own code, pipelines, dependencies and skills. 3,519 description characters.

| Skill | What it does | Good to know | Source |
|---|---|---|---|
| `agentic-actions-auditor` | Audits GitHub workflows that run AI agents for ways attackers could steer them. | In remote mode it runs gh api calls with owner, repo and ref read from the audited workflow files. | [trailofbits](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/agentic-actions-auditor/skills/agentic-actions-auditor) |
| `cvss-scoring` | Turns a vulnerability description into a CVSS v4.0 vector string. |  | [trailofbits](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/cvss-scoring/skills/cvss-scoring) |
| `fp-check` | Verifies whether a suspected security bug is real and documents the evidence. | Deep checks may build and run proof-of-concept code, so use a sandbox. Full mode needs the plugin's agents and hooks, which are not included. | [trailofbits](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/fp-check/skills/fp-check) |
| `gha-security-review` | Reviews GitHub Actions workflows for flaws an outside attacker could exploit. | Some reference details may be out of date, so check the current docs. | [getsentry](https://github.com/getsentry/skills/tree/c6bfe453920f579a497019f3b03e8adbf182c32d/skills/gha-security-review) |
| `security-audit` | Runs structured security audits or diff reviews of a codebase with reviewer subagents. | Full audits start 50+ read-only subagents and write to ~/security-audit-skill/. The runner passes your whole shell environment to the agent CLI, so use a container. | [cloudflare](https://github.com/cloudflare/security-audit-skill/tree/ff8913ca900023b4b50b7d0db54fb9c321d7d29f/skills/security-audit) |
| `semgrep` | Runs a Semgrep scan with chosen rulesets and merges the results into SARIF. | Clones 12+ third-party rule repositories from GitHub at their latest version and queries the Semgrep registry. | [trailofbits](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/static-analysis/skills/semgrep) |
| `semgrep-rule-creator` | Helps write and test custom Semgrep rules. | Has the agent fetch seven Semgrep and Trail of Bits docs from GitHub main branches on every run. | [trailofbits](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/semgrep-rule-creator/skills/semgrep-rule-creator) |
| `skill-scanner` | Checks a skill for prompt injection, malicious scripts and risky permissions before you install it. | Downloads pyyaml from PyPI on first run. The scanner has coverage gaps, so a clean result is not proof. | [getsentry](https://github.com/getsentry/skills/tree/c6bfe453920f579a497019f3b03e8adbf182c32d/skills/skill-scanner) |
| `supply-chain-risk-auditor` | Audits project dependencies for advisories, abandoned packages and risky install scripts. | Sends your dependency names and versions, including private ones, to public APIs, and sends your gh token to api.github.com. | [trailofbits](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/supply-chain-risk-auditor/skills/supply-chain-risk-auditor) |

### Cloudflare (`cloudflare-stack`, 7)

Workers, Durable Objects, email, deployment. 1,384 description characters.

| Skill | What it does | Good to know | Source |
|---|---|---|---|
| `agents-sdk` | Build AI agents with Cloudflare's Agents SDK. | A few code examples need small corrections, such as a missing await in routing.md. | [cloudflare](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/agents-sdk) |
| `cloudflare` | Chooses Cloudflare products for a task and points to docs. | Mostly a directory of Cloudflare docs, so it needs web access. Links to sister skills that are only partly in this pack. | [cloudflare](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/cloudflare) |
| `cloudflare-email-service` | Send and receive email through Cloudflare Email Service. | Needs a Cloudflare account and a domain. Setup changes DNS, test commands can send real mail, and sending can cost money. | [cloudflare](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/cloudflare-email-service) |
| `durable-objects` | Build and review Cloudflare Durable Objects correctly. | Ignore the wrangler d1 command in references/workers.md for listing objects, it does not do that. | [cloudflare](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/durable-objects) |
| `turnstile-spin` | Adds Cloudflare Turnstile bot protection to a form and backend. | Needs a Cloudflare API token and creates a real widget. Skip the optional persist step, it copies unpinned scripts into your project. | [cloudflare](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/turnstile-spin) |
| `workers-best-practices` | Production rules for writing and reviewing Cloudflare Workers. |  | [cloudflare](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/workers-best-practices) |
| `wrangler` | Safe Wrangler CLI use in existing Cloudflare Workers projects. | Needs a Cloudflare account for remote work. For new projects it prefers the newer cf command line tool. | [cloudflare](https://github.com/cloudflare/skills/tree/632f781b4a1f889050af7dbf70e83375135ba1ad/skills/wrangler) |

### Payments (`payments`, 4)

Stripe integration. 2,562 description characters.

| Skill | What it does | Good to know | Source |
|---|---|---|---|
| `connect-recommend` | Recommends a Stripe Connect setup for marketplaces and platforms. | Searches the web for a company you name. Advice covers Stripe only and does not suggest other payment providers. | [stripe](https://github.com/stripe/ai/tree/c7a0580169add3913fded64b9aeb6c43e87ca794/skills/connect-recommend) |
| `stripe-best-practices` | Steers Stripe integrations toward current APIs, safe keys and webhooks. | Recommends Stripe's own products (Metronome, Tax, Atlas, Taxually) and names a metronome skill that is not included. Version numbers may age. | [stripe](https://github.com/stripe/ai/tree/c7a0580169add3913fded64b9aeb6c43e87ca794/skills/stripe-best-practices) |
| `stripe-docs` | Reads and searches Stripe docs and API reference from the terminal. | Needs Stripe CLI 1.50.9 or newer. Some docs need stripe login. | [stripe](https://github.com/stripe/ai/tree/c7a0580169add3913fded64b9aeb6c43e87ca794/skills/stripe-docs) |
| `stripe-implementation-planner` | Plans which Stripe products to use for a new integration. | Sends your business description to Stripe through the Stripe CLI. May install the CLI, after asking. | [stripe](https://github.com/stripe/ai/tree/c7a0580169add3913fded64b9aeb6c43e87ca794/skills/stripe-implementation-planner) |

## Sources and licenses

| Project | Skills | License | Commit |
|---|---|---|---|
| [affaan-m/ecc](https://github.com/affaan-m/ecc) | 26 | MIT | `c5e112a` |
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | 37 | Apache-2.0 | `8c4d399` |
| [anthropics/skills](https://github.com/anthropics/skills) | 5 | Apache-2.0 | `c82f95b` |
| [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | 1 | MIT | `ff8913c` |
| [cloudflare/skills](https://github.com/cloudflare/skills) | 8 | Apache-2.0 | `632f781` |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | 36 | MIT | `90606af` |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | 14 | MIT | `82d613b` |
| [expo/skills](https://github.com/expo/skills) | 23 | MIT | `759923e` |
| [getsentry/skills](https://github.com/getsentry/skills) | 7 | Apache-2.0 | `c6bfe45` |
| [mattpocock/skills](https://github.com/mattpocock/skills) | 9 | MIT | `349eb10` |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 1 | MIT | `babcba7` |
| [obra/superpowers](https://github.com/obra/superpowers) | 8 | MIT | `522986d` |
| [stripe/ai](https://github.com/stripe/ai) | 4 | MIT | `c7a0580` |
| [supabase/agent-skills](https://github.com/supabase/agent-skills) | 2 | MIT | `c9be0e9` |
| [trailofbits/skills](https://github.com/trailofbits/skills) | 9 | CC-BY-SA-4.0 | `c8b8821` |
| [twostraws/SwiftUI-Agent-Skill](https://github.com/twostraws/SwiftUI-Agent-Skill) | 1 | MIT | `f2920b6` |
| [wshobson/agents](https://github.com/wshobson/agents) | 6 | MIT | `ec7a90c` |

Thank you to everyone who wrote these. If you like a skill, give its project a star.
