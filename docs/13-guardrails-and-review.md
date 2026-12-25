# Guardrails, agents and skill audit

Instructions in `CLAUDE.md` are requests. Claude usually follows them, and sometimes it does not. For the few things that must not happen, the kit uses mechanisms that run outside the model.

| Layer | What it does | File |
|---|---|---|
| Deny rules | Stop Claude from reading `.env` files, `~/.ssh` and `~/.aws` with its file tools | [`settings.example.json`](../settings.example.json) |
| Guard hook | Checks a command or edit before it runs | [`hooks/kit-guard.py`](../hooks/kit-guard.py) |
| Project check | Runs your type check or tests before Claude says "done" | [`hooks/stop-check.py`](../hooks/stop-check.py) |
| Formatter | Formats each file Claude edits with your formatter | [`hooks/format-on-edit.py`](../hooks/format-on-edit.py) |
| Secret check | Stops a commit that contains a key or a `.env` file | [`templates/git-hooks/pre-commit`](../templates/git-hooks/pre-commit) |
| Agents | Review, test and research in a context of their own | [`agents/`](../agents/) |
| Skill audit | Shows what your skills cost and where they overlap | [`skills/skill-audit`](../skills/skill-audit/SKILL.md) |

None of this is a sandbox. A determined or manipulated agent can get around it, for example through a script. For untrusted code use a container or a separate machine.

## The guard hook

| Rule | Stops | Why |
|---|---|---|
| `no-verify` | `git commit --no-verify`, `git commit -n`, `git -c core.hooksPath=…`, setting `core.hooksPath` to an absolute path such as `/dev/null` | The check fails, so the agent skips the check |
| `force-push` | `git push --force`, `-f`, `+branch` | Overwrites work on the remote. `--force-with-lease` stays allowed |
| `discard-work` | `git reset --hard`, `git checkout .`, `git restore .`, `git clean -f`, `git stash clear`, but only if something would be lost. Commit first and reset in a separate command | Uncommitted work cannot be brought back. After a commit or `git stash -u` the same command passes |
| `pipe-to-shell` | `curl … \| bash`, `bash -c "$(curl …)"`, `bash <(curl …)` | Runs code nobody has read |
| `linter-config` | Edits to an existing ESLint, Prettier, Biome, Ruff or similar config | Makes the error disappear and leaves the code as it was. Creating a new config is allowed |

When a rule stops something, Claude sees the reason and what to do instead.

**Switch it on.** A fresh install does this for you. If you already had a `settings.json`, the installer copies the hook and leaves your settings alone. Merge the `hooks` and `deny` blocks from [`settings.example.json`](../settings.example.json) yourself, then start a new session.

**Switch a rule off.** You changed a linter config on purpose? Start Claude with the rule disabled:

```bash
KIT_GUARD_OFF=linter-config claude        # comma-separated, or "all"
```

**Check that it works,** from the kit folder:

```bash
python3 kit.py doctor
```

It reads your global settings, sends `kit-guard` a command it must block, and reports a missing script, a broken settings file or a rule that is switched off. It runs the line your settings register for `kit-guard` as it stands, with anything you added to it. Run it after you change your settings. A guard that is gone makes no noise.

**Go back.** The installer keeps replaced files in `~/.claude/backups/`. Copy them back and remove the `hooks` block from `settings.json`.

In a very large repository `git status` can take longer than the 3 seconds the hook waits. `discard-work` then lets the command pass.

The hook needs `python3`. Without it, nothing is blocked. The installer tests this and tells you. The kit is tested on macOS and Linux; the hook is untested on Windows.

## The project check

Claude can believe a change works while the type check is red. `stop-check` runs one command of your choice when Claude wants to finish. If it fails, Claude gets the last lines and keeps working. If it is still red after that, you get a message. A green state is not checked again until a file changes. If the command itself writes files that git sees, it runs every time.

The installer copies the script. You switch it on per project, in `.claude/settings.local.json`, with a command that takes seconds and not minutes:

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "timeout": 310,
            "command": "[ ! -f \"$HOME/.claude/hooks/stop-check.py\" ] || python3 \"$HOME/.claude/hooks/stop-check.py\" 'npm run typecheck'"
          }
        ]
      }
    ]
  }
}
```

## Format after every edit

`format-on-edit` runs your formatter on the one file Claude just edited. If the formatter changed the file, Claude is told. If it fails, for example on a syntax error, Claude sees the message. If the formatter is missing or takes too long, you get a message and the session goes on.

**Measure first.** If the project is not formatted yet, the first edit to a file rewrites the whole file and buries the real change. Check it with your formatter, for example:

```bash
node_modules/.bin/prettier --check .      # or: ruff format --check .
```

If it lists many files, format the project once in a commit of its own, or leave the hook off. If it reports errors, fix the formatter first.

The installer copies the script. You switch it on per project, in `.claude/settings.local.json`:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write|MultiEdit",
        "hooks": [
          {
            "type": "command",
            "timeout": 40,
            "command": "[ ! -f \"$HOME/.claude/hooks/format-on-edit.py\" ] || python3 \"$HOME/.claude/hooks/format-on-edit.py\" 'node_modules/.bin/prettier --write --ignore-unknown'"
          }
        ]
      }
    ]
  }
}
```

For a formatter that handles one language, limit the files: put `--only '*.py'` before the command `'ruff format --force-exclude'`. Without `--force-exclude`, Ruff also formats files your project excludes, because the hook names the file directly. `--only` can be repeated. `--timeout SECONDS` changes the limit of 30 seconds; keep the hook's own `timeout` a little higher.

The hook leaves files outside the project folder and in `.git` or `node_modules` alone. It does not see notebooks or files that Claude changes through a shell command. If Claude switches to a git worktree during a session, files there may stay unformatted; start Claude in the worktree instead. A formatter that is stopped while it writes can leave an incomplete file.

## The secret check

A key that reaches GitHub must be replaced, even if you delete it a minute later. This git hook stops it before the commit. It needs [gitleaks](https://github.com/gitleaks/gitleaks) 8.19 or newer (`brew install gitleaks`) and says so if it is missing. Copy it into each project, from the kit folder:

```bash
cp -n templates/git-hooks/pre-commit /path/to/project/.git/hooks/
```

`cp -n` leaves an existing hook alone. If your project uses Husky or another hook manager, add the gitleaks line there instead. It works for your own commits too, not only for Claude's. Git does not run it for a merge without conflicts.

## Rules for one part of the code

A long `CLAUDE.md` costs context in every session. Claude Code can load a rule only when it works with matching files. Put it in `.claude/rules/`, for example `.claude/rules/database.md`:

```markdown
---
paths:
  - "supabase/migrations/**"
---
Every new table gets row level security in the same migration.
```

## The agents

The session that wrote the code has already convinced itself that the code is right. A subagent starts without that history.

```
Use the code-reviewer agent on the uncommitted changes.
Task was: login must survive an expired session token.
```

Give it the task and the diff, and leave out your own opinion of the result. The agent reports a defect only if it can name the line, the trigger and the missing safeguard. "No findings" is a valid answer. To work through the findings, use the [`review-feedback`](../skills/review-feedback/SKILL.md) skill, which checks every finding against the code first.

Claude Code also ships `/code-review`. Use that for a quick pass on a diff. The agent is for a review against the task, with a fixed standard of proof.

The other agents work the same way: give them the task, the place to look and what "done" means.

| Moment | Agent |
|---|---|
| Before you build something larger | `researcher` (does it exist already?), then `plan-critic` |
| A bug resists two attempts | `bug-hunter` |
| The build or CI is red | `build-fixer` |
| The change works | `simplifier`, then `code-reviewer` |
| It touches login, payments, uploads or webhooks | plus `security-reviewer` |
| It touches the schema, queries or access rules | plus `database-reviewer` |
| Before a release | `app-tester`, `docs-checker`, `release-checker` |
| Before you publish a text | `fact-checker` |

You do not need all of them for every change. A typo needs none. Most agents have no edit tools. `build-fixer` changes files, and agents with `Bash` could do so through commands, so treat "read-only" as an instruction and not as a lock.

## The skill audit

Installed skills put their name and description in front of Claude in each session, except those marked `disable-model-invocation: true`. Type `/skill-audit`, or run the script directly:

```bash
python3 ~/.claude/skills/skill-audit/scripts/skill_audit.py
```

You get the number of skills, the total length of all descriptions, faults and overlapping pairs. The script only reads. Retiring a skill is a separate step that needs your yes for each one.
