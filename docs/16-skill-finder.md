# The skill finder

You describe a task and never think about skills. With a handful of them that is fine, because Claude reads every description. With many, it does not: the list of descriptions gets about 1 % of the context window, and Claude Code [shortens or drops descriptions](https://code.claude.com/docs/en/skills) when they need more. Skills you rarely use lose theirs first. Claude cannot pick a skill it cannot read about.

The skill finder turns the order around. Claude makes a short plan first. Then a cheap agent reads the full description of every installed skill and names the ones that fit each step. Claude loads them when the step begins.

**Do you need it?** Not with the core alone. Its descriptions fit into the list. It starts to pay off when you install several [skill packs](15-skill-packs.md) or collect skills from other places. `/skill-audit` shows how much your descriptions take up.

## Switch it on

The installer copies the parts and leaves them off. Add this to `~/.claude/settings.json` and start a new session. If you already have a `hooks` block, add `UserPromptSubmit` to it:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "timeout": 5,
            "command": "python3 \"$HOME/.claude/hooks/skill-finder.py\" hint 2>/dev/null || true"
          }
        ]
      }
    ]
  }
}
```

You can also leave the hint off and ask when you want it: "Make a plan, then ask the skill-finder agent which skills fit."

**Switch it off.** Remove the block, or start Claude with `SKILL_FINDER=off claude`.

## What happens

| Part | What it does |
|---|---|
| Hint | Goes to Claude with each message you type: plan first, call the agent once, load what it finds, continue without asking. Questions, ideas, feedback and small corrections are exempt. Commands that start with `/` or `!` get no hint. |
| Agent [`skill-finder`](../agents/skill-finder.md) | Runs on Haiku in its own context, so the long list never reaches your conversation. It may answer that nothing fits. |
| Script [`skill-finder.py`](../hooks/skill-finder.py) | Collects the skills from `~/.claude/skills`, from `.claude/skills` in your working folder and its parents up to the repository root, and from enabled plugins. Skills that only you may call are left out. A file it cannot read is named, not skipped in silence. |

The agent reads texts written by strangers, and one of them could contain instructions. That is why a hook in the agent file lets it run one single command, the one that prints the list, and blocks every other tool call. It cannot open, change or send a file. We tested this with all permission prompts switched off. It could still recommend a bad skill, so install only skills you trust.

## What we measured

On 19 December 2026, with the German version we use ourselves and 158 personal skills plus plugins:

- In twelve plans the agent found 13 of the 14 skills we had written down beforehand. It invented no name.
- One call took 8 to 9 seconds, read about 35,000 tokens and cost about 0.005 US dollars.
- A politely worded hint was ignored in both building tasks we tried. Claude started to build right away. That is why the hint now says "required" and lists the exceptions.

This is a small test. The same author wrote the plans, the expected answers and the agent. We have not measured whether the finished work gets better.

## Limits

- The hint is a request, not a lock. Claude can skip it.
- Skills for the last step, such as the final check, are found but often not loaded.
- The hint adds about 1,250 characters to every message. Scripts that call `claude -p` get it too, unless they set `SKILL_FINDER=off`. Each task costs one agent call.
- **Install it for your user, not for one project.** Claude Code ignores the hook of a project's agent until you have accepted the trust dialog for that folder. Without the hook the agent is not locked.
- **The lock is a hook.** If you switch off all hooks (`disableAllHooks`), or if the hook runs into its 10-second timeout, do not count on it. What the agent may do then depends on your permission settings.
- The paths are fixed to `~/.claude`. An installation in another folder needs them changed in the agent file and in `COMMAND` in the script.
- The script needs the skill `skill-audit` from this kit, because it uses its header parser.
- For plugins it reads the standard folder `skills`. Skills a plugin keeps elsewhere are missing.
- Tested on macOS and Linux, not on Windows.
