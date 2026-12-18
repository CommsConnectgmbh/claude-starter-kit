# Routing and review

- Start with Claude Sonnet 5.5. Turn each request into a self-contained handoff with the
  intended outcome, constraints and acceptance checks.
- Use Claude Fable 5.2 for architecture, difficult plans and independent acceptance review
  when available. With Claude Pro alone, use the models included in your plan for the
  separate planning and implementation stages. Arrange a second reviewer for acceptance.
- Use `gemini-code` for public implementation with Gemini 4 Neon, or Carbon for large refactors.
  Run it in a linked worktree with its required sandbox, hook and Git transport block.
- Use Codex for writing, email, browser work, cross-checks and implementation when Gemini
  is unavailable or the work is ineligible for Gemini. The author and reviewer must be different.
- Use `gemini-research` for public research. Condense long documents locally with docling
  and Ollama. Verify amounts and deadlines from the original and count with scripts.
- Keep customer and personal data out of consumer plans, including Claude Pro/Max.
  Use an approved business workspace covered by a data processing agreement or process
  those data locally. Never send them to Gemini. Check the worktree and prompt before any
  handoff. Install the `privacy-guard.py --brain` hook for additional checks.
- Use 3 to 5 agents only when work splits into at least three independent parts with separate
  files. Keep coupled work with one agent. Give each agent one complete assignment, then stop it.
  Near 200k tokens of context, save the state and continue with a fresh agent. If the same change
  is blocked twice, rethink its scope before resubmitting.
