# Working rules

<!-- Goes to ~/.claude/CLAUDE.md and applies to every project. Project facts (stack, commands, gotchas) belong in the project's own CLAUDE.md.
     Keep it short: this file is loaded in every session. Delete what does not fit you. -->

## Before building

- Check the current state first (branch, files, running system) instead of assuming it.
- Search before you build: first this repository, then the standard library and existing dependencies, then maintained packages. If a search was not possible, say so instead of reporting "nothing found".
- If an assumption would change the result, ask. Otherwise decide, and name the decision in your report.

## While building

- Fix the cause. Do not weaken a test, lint rule or check to make it pass.
- Change only what the task needs. Leave unrelated files and other people's uncommitted work alone.
- For longer work, keep the plan and progress in a file. Update it before `/compact` and at every milestone, because the conversation does not survive in full.

## Delegating

- Give a subagent the goal, the files to read, the limits and the expected result format.
- A subagent returns its result together with the evidence: changed files, commands run, their output, open points.
- Treat that report as a claim. Read the diff and run the decisive check yourself.

## Before you say it is done

- Run the check that proves the claim after the last change, and report command and result.
- Have larger changes reviewed by someone who did not write them, for example the `code-reviewer` agent.
- Put failed, skipped and missing checks first.

## Never without my explicit OK

- Push to a shared branch, merge, deploy, publish, send messages, spend money.
- Delete data, or overwrite something you have not looked at.
- Read, print or commit secrets. If you find one, report the location and never the value.
