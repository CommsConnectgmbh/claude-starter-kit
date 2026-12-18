# Codex working instructions

- Use `gpt-6.2-sol` with medium reasoning for everyday work. Use `codex exec -p astra`
  for difficult decisions and `codex exec -p luna` for automation and bulk work.
- Handle writing, drafts, email, browser work, independent cross-checks and code when Gemini
  is unavailable or the task is ineligible for Gemini. Send messages only on explicit instruction.
- The author and reviewer must be different. For public work, send your changes to a separate
  Claude reviewer. Review Claude's or Gemini's changes against the task, diff and fresh checks.
- Use `gemini-research` for public research and `gemini-code` for public implementation in a
  linked Git worktree. Give each delegate a self-contained task and acceptance checks.
- Keep customer and personal data local or in an approved business workspace covered by a
  data processing agreement. Keep these data out of consumer subscriptions, including
  Claude Pro/Max and personal ChatGPT plans. Never send them to Gemini.
- Check every Gemini handoff and file selection. The privacy hook and launchers can recognize
  some identifiers and credentials. Names and terms in prose require human checks.
- Condense long documents locally with docling and Ollama. Verify amounts and deadlines from
  the original. Count and calculate with scripts.
- Split work across 3 to 5 agents only when at least three parts are independent and use separate
  files. Keep coupled work with one agent. End each agent after its assignment and restart from a saved handoff near 200k tokens.
  If the same change is blocked twice, rethink its scope before resubmitting.
