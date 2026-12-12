# Advanced setup

[Deutsch](README.de.md) · **English**

The [setup guide](../docs/11-advanced-setup.md) covers the optional model roles, account setup and data boundaries. The [core kit](../README.md) also works with Claude Pro alone.

| File | Purpose |
|---|---|
| [Codex templates](codex/) | GPT-6.2 Sol with medium reasoning, Astra for difficult decisions, Luna for automation |
| [Claude instructions](claude/CLAUDE.snippet.md) | Sonnet 5.5 routes work, Fable 5.2 plans and reviews, a different author implements |
| [gemini-research](tools/gemini-research) | Public research and sourced summaries with Hydrogen, or Neon for deeper work |
| [gemini-code](tools/gemini-code) and [Antigravity hook](hooks/agy-guard.py) | Public coding with Neon or Carbon in a linked worktree, using the terminal sandbox and Git transport block |
| [Privacy hook](hooks/privacy-guard.py) | PreToolUse policy for Claude Code and Codex |
| [Local summarizer](tools/lokal-zusammenfassen) | Prepare long documents locally with Ollama and count table rows with scripts |

The coding launcher requires Python 3.9+, Git and Antigravity CLI on macOS or Linux. Keep this directory intact so both Gemini tools can load the shared privacy checks. Install and test the hook as described in the [coding setup](../docs/11-advanced-setup.md#44-gemini-coding-in-a-linked-worktree).

Limit of the hook: it checks commands and tool paths, not what a script does. A test or build script that Gemini edits and runs can read any file your user can read, unless the Antigravity sandbox stops it. Use `gemini-code` only for public code and on a machine where that risk is acceptable.
