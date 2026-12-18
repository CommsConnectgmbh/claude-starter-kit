---
name: ship
description: "Take a finished change to a reviewed pull request, and to merge if the user asked for that: check it like a user, simplify, independent review, small commit, PR with evidence, green CI. Use for 'ship it', 'open the PR', 'get this merged', 'mach den PR', 'ab damit'. Not for half-finished work, open design questions or watching a live site after deploy (use canary)."
argument-hint: "[short description of the change]"
user-invocable: true
---

# Ship a finished change

At the end the change is in a pull request with proof that it works, or it is clear what stops it.

1. **Look at what would ship.** `git status` and the full diff. Stage only files that belong to this change, by name. Leave other people's uncommitted work alone. Not on a feature branch yet? Create one.
2. **Check it like a user.** Build with the command CI uses, run the tests, then use the changed flow once for real: browser for a web page, request for an API, command for a tool. No test for the changed behavior? Add one, or say in the PR that there is none.
3. **Simplify.** `/simplify` or the `simplifier` agent on the diff. Repeat the checks after every edit.
4. **Have it reviewed.** Use the `code-reviewer` agent with the task and the diff, plus `security-reviewer` or `database-reviewer` when login, permissions, payments, uploads or the schema are touched. Work through [the risk questions](references/diff-risk.md) yourself. Judge every finding with `review-feedback`, fix the confirmed ones, and go back to step 2 for the affected parts.
5. **Commit and open the PR.** One topic per PR. The text says what changed, why, how it was checked (commands and results, screenshot for visible changes) and what was not checked.
6. **CI.** Wait for it. Fix red checks at the cause. Do not re-run until it happens to pass, and do not skip hooks.
7. **Merge only if the user asked for it** in this conversation or the project rules allow it. A merge that deploys, migrates data or changes permissions or payments always needs an explicit yes. If there is a live site, run `canary <url> --baseline` before the merge and `canary <url>` afterwards.

Report: link, state of CI, evidence, open points.
