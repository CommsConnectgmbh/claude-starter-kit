[Deutsch](11-advanced-setup.de.md) · **English**

# Advanced setup for Claude Code, Codex, Gemini and local tools

Model configuration as of **12 December 2026**. Start with one tool and add the others as needed. The core kit also works with Claude Pro alone.

## 1. Assign the roles

| Role | Model or tool | Work |
|---|---|---|
| Coordinator | Claude Sonnet 5.5 | Take the request, write a self-contained assignment and route it. |
| Planner and reviewer | Claude Fable 5.2 | Plan difficult changes, review the implementation and check the evidence against the assignment. |
| Implementation | Gemini 4 Neon, or Gemini 4 Carbon for large refactors | Edit public code and run local checks through the protected coding launcher. |
| Writing and cross-checks | Codex with `gpt-6.2-sol`, medium reasoning | Write, draft email, use the browser, cross-check work and implement when Gemini is unavailable or the task is ineligible for Gemini. Reserve `gpt-6.2-astra` for difficult decisions and use `gpt-6-luna` for automation. |
| Research | `gemini-research` | `gemini-4-hydrogen-high` by default, `gemini-4-neon-high` for deeper public research. |
| Local preparation | Ollama and docling | Convert and condense documents locally. Verify dates and amounts from the original and count rows with a script. |

Use different authors and reviewers. Fable can review code written by Gemini. Ask Codex to cross-check a plan written by Fable. If Codex writes the code, give the diff to an independent reviewer who can receive the data. A review should include the acceptance checks, relevant test output and any gaps in verification. [OpenAI model announcement](https://openai.com/index/introducing-gpt-6-2-astra-sol/), [Anthropic model announcement](https://www.anthropic.com/claude-fable-and-mythos-5-2), [Antigravity models](https://antigravity.google/docs/models/).

**With Claude Pro alone**, use Sonnet to break a public request into a plan and an implementation task, then work in a separate implementation session. Ask another person to review the resulting diff, or use a separate available model that did not author it. Fable on Pro requires usage credits. The workflow can run with the models included in your plan. [Claude plans and pricing](https://claude.com/pricing), [Fable usage by plan](https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan).

## 2. Compare prices and allowances

The table uses published US-dollar list prices where verified. Check regional checkout prices and the account's usage screen before subscribing.

| Plan | Published price | Allowance |
|---|---|---|
| ChatGPT Business Standard | $25 per seat monthly or $20 per seat per month billed annually | Work and Codex share the allowance. Tasks vary in usage, and published message ranges are estimates for specific models. [Billing](https://help.openai.com/en/articles/8792536-managing-billing-and-seats-in-chatgpt-business), [Usage](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex). |
| ChatGPT Business Premium | $125 per seat monthly or $100 per seat per month billed annually | Higher Work and Codex allowance, without a five-hour cap. [Billing](https://help.openai.com/en/articles/8792536-managing-billing-and-seats-in-chatgpt-business). |
| Claude Pro | $20 monthly or $200 billed annually | Includes Claude Code. Five-hour and weekly limits apply across models. Fable requires usage credits. [Pricing](https://claude.com/pricing), [Pro usage](https://support.claude.com/en/articles/8325606-what-is-the-pro-plan). |
| Claude Max / Ultra | $100 / $200 monthly | Max includes 5× Pro usage. Ultra lists 10× Pro weekly usage and no five-hour limit for verified accounts. Fable usage is included up to half of the plan's weekly usage. [Pricing](https://claude.com/pricing). |
| Claude Team | Standard $25 monthly / $20 billed annually per seat per month. Premium $125 / $100 on the same basis. | Premium has higher usage. [Pricing](https://claude.com/pricing). |
| Google AI Pro | See regional checkout | Paid Pro includes Hydrogen, Neon and Carbon. Google lists five-hour refreshes and a weekly limit. Extra AI credits are optional. [Google One plans](https://one.google.com/intl/de_de/about/google-ai-plans/), [Antigravity pricing](https://antigravity.google/pricing), [Models](https://antigravity.google/docs/models/). |

For regular new ChatGPT Business subscriptions, OpenAI's current signup and billing guides list a minimum of one paid Standard or Premium seat. [Signup](https://help.openai.com/en/articles/8980713-sign-up-for-chatgpt-business).

<details>
<summary>October 2026 comparison in euros</summary>

Historical figures from 3 October 2026. Use the published prices above for current US-dollar pricing and check the regional checkout for current euro prices.

Costs mainly depend on which Codex seats you choose and how much you work with Claude. **Start with the Codex seats:** ChatGPT Business requires at least 2 seats. There are two types:

| Seat | Price | Codex allowance per 5 hours (according to OpenAI) |
|---|---|---|
| Standard | 21 € with annual billing / 26 € with monthly billing | same as Plus: GPT-6 Astra 5–45, GPT-6 Sol 15–150, GPT-6 Luna 350–3.000 messages |
| Business 100 US-$ | 100 US-$ (euro price not listed on the page) | GPT-6 Astra fully included in the allowance, same allowance as Pro 5x: Astra 25–225, Sol 70–700, Luna 1.750–14.000 |

When you use up the allowance, you buy additional credits. For using Codex as your base throughout the working day, this setup uses a 100-US-$ seat plus a Standard seat. That came to around **130 € per month** for us. Source: [chatgpt.com/codex/pricing](https://chatgpt.com/de-DE/codex/pricing/?type=team).

This gives you the following combinations. The footnote shows how the costs were calculated.[^rechenweg]

| | Entry level: small Codex base | Recommended: full Codex base | With a bigger brain | Everything in Claude |
|---|---|---|---|---|
| Components | 2 Standard seats + Claude Pro + Google AI Pro + Ollama | 100-$ seat + Standard seat + Claude Pro + Google AI Pro + Ollama | same as “full”, but with Claude Max 5x | Claude Max 20x |
| Monthly cost excluding VAT | **88,48 €** (75,48 € with annual billing) + credits as needed | **around 166 €** (130 € + 18 € + 18,48 €) | **around 238 €** | **180 €** |
| Codex allowance | same as Plus | same as Pro 5x, Astra included | same as Pro 5x | none |
| Claude allowance | Pro | Pro | Max 5x | Max 20x |
| DPA for customer data | Codex | Codex | Codex | **none** |

If Claude also needs to receive customer data, add Claude Team to the comparison. Claude Team has a DPA. With 1 Premium + 1 Standard seat, it costs 126,27 € with monthly billing or 108 € with annual billing. Together with 2 Standard Codex seats and Google AI Pro, that comes to 196,75 € with monthly billing or 168,48 € with annual billing.

[^rechenweg]: Calculation: A Standard seat costs 26 € with monthly billing / 21 € with annual billing. The 130 € comes from the actual bill for 1 Business-100-$ seat + 1 Standard seat. Claude Pro: 18/15 €; Max 5x: 90 €; Max 20x: 180 € (200 US-$, euro price derived from the ratio of 100/200 $ to 90 €). Google AI Pro: 21,99 € including VAT = 18,48 € excluding VAT. Claude Team Premium: 105,23/90 €, Standard: 21,04/18 €. The calculation for the larger combination is: 238 € = 130 + 90 + 18,48.

Sources (as of 03.10.2026): [claude.com/pricing](https://claude.com/pricing), [chatgpt.com/pricing](https://chatgpt.com/pricing), [one.google.com](https://one.google.com). Prices change. Check them yourself before subscribing.

</details>

## 3. Keep customer and personal data within the approved workspace

Keep customer and personal data out of every consumer subscription, including Claude Pro and Max. Use an approved business workspace with a DPA or process those data locally.

| Service | Data policy for this setup |
|---|---|
| ChatGPT Business | Use an approved workspace covered by a data processing agreement (DPA). OpenAI excludes business data from training by default. [Business privacy](https://openai.com/enterprise-privacy/), [DPA](https://openai.com/policies/data-processing-addendum/). |
| Personal ChatGPT plans and Claude Pro/Max/Ultra | Public or otherwise non-sensitive tasks only. Review the model improvement settings. [OpenAI data controls](https://help.openai.com/en/articles/7730893-data-controls-faq), [Claude privacy settings](https://privacy.claude.com/en/articles/10301952-updates-to-our-privacy-policy). |
| Claude Team | Commercial terms incorporate a DPA. Check organizational approval and the actual account before using it with customer data. [DPA](https://privacy.claude.com/en/articles/7996862-how-do-i-view-and-sign-your-data-processing-addendum-dpa), [Training policy](https://privacy.claude.com/en/articles/7996885-how-do-you-use-personal-data-in-model-training). |
| Gemini / Antigravity | Public tasks and inputs only. Never send customer or personal data to Gemini, including in prompts, workspace files, test fixtures or logs. Review the product's telemetry choices. [Antigravity settings](https://antigravity.google/docs/settings/). |
| Ollama on your machine | Use a downloaded local model and local document processing. [Ollama download and local models](https://ollama.com/download). |

## 4. Set up the tools

### 4.1 Codex

Install and sign in to [Codex](https://developers.openai.com/codex/cli/). Select your Business workspace for approved customer work. Merge [the default configuration](../advanced/codex/config.toml.example) into `~/.codex/config.toml`, then copy [the Astra profile](../advanced/codex/astra.config.toml) and [the Luna profile](../advanced/codex/luna.config.toml) to `~/.codex/`. Add the [working instructions](../advanced/codex/AGENTS.example.md) to `~/.codex/AGENTS.md`. Run `codex exec "Reply with ok"` and `codex exec -p astra "Reply with ok"`. Check the reported model in each run. [Business model access and CLI requirements](https://help.openai.com/en/articles/12003714-chatgpt-business-models-and-limits).

### 4.2 Claude Code

Install [Claude Code](https://code.claude.com/docs/en/setup), sign in with Claude Pro and turn off model improvement under Settings → Privacy if enabled. Add the [routing instructions](../advanced/claude/CLAUDE.snippet.md) to `~/.claude/CLAUDE.md`. Use `/model` to see which models are available to your account. Set up the privacy hook from section 5 if you use connected tools.

### 4.3 Gemini research

Install the [Antigravity CLI](https://antigravity.google/docs/cli/), start `agy` and sign in. Use `agy models` to check availability. In the CLI settings, turn off **Enable Telemetry**. Keep the [advanced directory](../advanced/README.md) together and put its `tools` directory on your PATH, or run the tools by path.

```bash
./advanced/tools/gemini-research "Find the latest stable Python version and its release notes"
./advanced/tools/gemini-research -m gemini-4-neon-high "Compare the published Python release schedules"
```

With `-C`, the tool stages small UTF-8 files from an explicitly selected public directory. It skips symlinks, binary files and files that trigger the privacy checks. Review the source directory yourself. The checks cannot recognize every name, contractual term or credential. Output containing a detected identifier or secret is withheld from stdout. Full replies and diagnostics are stored in private files under `~/.local/state/gemini-research` by default.

### 4.4 Gemini coding in a linked worktree

The included launcher supports **macOS and Linux** and requires Python 3.9+, Git and an Antigravity CLI that supports the terminal sandbox and global hooks. Keep the starter kit outside the target worktree. Use only a trusted public repository and inspect its files, ignored files, instructions and local build scripts before starting. Use an Antigravity configuration without untrusted hooks, plug-ins or extra file and network permissions.

1. Run `./advanced/tools/gemini-code --hook-config`. Merge the printed group into `~/.gemini/config/hooks.json`, preserving other entries. From a disposable public worktree, use `/hooks` in Antigravity to check that the group is active. Keep the same Python executable and kit location when running the launcher. [Antigravity hook registration](https://antigravity.google/docs/hooks/?tab=cli).
2. In the target repository, create a linked worktree with `git worktree add -b task/public-example ../example-worktree`. Return to the starter kit and run the launcher, pointing `-C` at that worktree's root. Use `-m carbon` only for a larger refactor.
3. Read the resulting diff and run the checks as the reviewer. Ask for the actual check output when the model reports a result.

```bash
./advanced/tools/gemini-code -C /path/to/example-worktree "Add a public example and run its local tests"
```

The launcher rejects a main checkout and sensitive task or repository paths, checks the registered hook using allowed and denied probes, and enables the terminal sandbox. The hook limits tool calls to local workspace operations, rejects sandbox bypasses, and blocks direct commit, push, deployment, package publication and other agents. The launcher filters inherited credential variables and disables all Git transports for Git subprocesses, including a push started by a build script. These controls rely on trusted local code and settings. The command hook cannot inspect everything running inside a test script, and Git transport restrictions apply to subprocesses that inherit their environment. [Terminal sandbox](https://antigravity.google/docs/sandbox/?tab=cli), [Headless permissions](https://antigravity.google/docs/cli/headless/).

Run the local tests without a subscription using `python3 -B -m unittest discover -s advanced/tests`. They use a stand-in for `agy` and a real local Git remote to test the push block. After upgrading Antigravity, verify in a disposable public worktree that the CLI reports a denied harmless Git configuration command and that a public file edit and local test work.

### 4.5 Ollama and docling

Install [Ollama](https://ollama.com/download) and pull a local model with `ollama pull gemma4:12b`. Install docling with `uv tool install docling` or `pip install docling`, then convert a document with `docling document.pdf --to md`. Use [lokal-zusammenfassen](../advanced/tools/lokal-zusammenfassen) to prepare a short local summary. Install `openpyxl` for Excel input and try `lokal-zusammenfassen --nur-text example.csv`.

## 5. Add privacy checks to the orchestration tools

Copy [privacy-guard.py](../advanced/hooks/privacy-guard.py) to the hook directory for each tool. It checks recognized Gemini calls for identifiers and customer paths. Claude's `--brain` mode also blocks customer-data connectors and customer directories. Merge the corresponding entry with your other hooks.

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

Follow your CLI's hook trust procedure and verify the hook with synthetic data before relying on it. Keep prompts and workspaces public for Gemini even when the hook is active.

## 6. Keep context short

Use medium reasoning for everyday Codex work. Reserve Astra for difficult decisions. List messages before opening just the ones you need, and keep each session focused on one topic. Convert long documents to text and condense them locally. Measure counts and totals with a script and check deadlines and monetary amounts against the source.
