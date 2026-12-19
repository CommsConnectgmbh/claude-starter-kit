#!/usr/bin/env python3
"""skill-finder: helps Claude find the skills that fit its plan.

With many skills installed, Claude Code shortens or drops descriptions in
Claude's own list. This script hands the full list to the cheap agent
skill-finder, which names the skills for each step of a plan.

  skill-finder.py hint        UserPromptSubmit hook: asks Claude to plan first and then
                              to call the agent. You switch it on in settings.json.
  skill-finder.py index PAGE  Name and full description of every skill Claude may call,
                              in pages, because Claude Code shortens long output.
  skill-finder.py only-index  PreToolUse hook of the agent: allows the index command
                              and blocks everything else.

How to switch it on, test results and limits: docs/16-skill-finder.md in the kit.
SKILL_FINDER=off silences the hint. The hint never holds up a message. Needs the
skill skill-audit next to it. Python 3.9+, standard library only, no network,
writes no files.
"""
import json
import os
import re
import sys

PAGE_CHARS = 28000  # Claude Code shortens command output at 30,000 characters
LINE_CHARS = 2000
CLAUDE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMAND = "python3 ~/.claude/hooks/skill-finder.py index "

HINT = """Skill finder (internal hint, do not mention it in your answer).
Ignore all of this for a question, a conversation about an idea, feedback or one small correction \
(a typo, a value, a name): answer directly.
For every other task in which something is built, changed, investigated or written, even if it looks small \
or the user says "just do it" (that means no questions, not no plan), \
the following is required before you change the first file or write the first draft.
1. Take a short look at the task, then make a short plan in steps.
2. Call the agent skill-finder with the plan (Agent tool with subagent_type: "skill-finder" and run_in_background: false, \
without personal or customer data) and continue only with its result. \
Your own skill list may be shortened, only the agent sees every description. Once per task, not again when you continue it.
3. Assign the skills it found to the steps, as many as needed. Load each one with the Skill tool when its step begins, \
including those for testing and review, before you report that you are done.
4. Give only independent parts to several agents and tell each one its skills. One agent does what belongs together.
5. Continue without asking about the plan. Rules on approvals and data still apply."""


def load_parser():
    """The header parser of skill-audit, so that the kit has only one."""
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.join(CLAUDE_DIR, "skills", "skill-audit", "scripts"))
    try:
        from skill_audit import parse_frontmatter
    except ImportError:
        return None
    return parse_frontmatter


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def section(data, key):
    return data[key] if isinstance(data.get(key), dict) else {}


def skill_roots(cwd):
    """(prefix, folder) of every place with skills. Later ones win: plugins, project, personal."""
    # Like Claude Code: the working folder and its parents up to the repository root, never beyond.
    chain = [cwd]
    while not os.path.exists(os.path.join(chain[-1], ".git")) and os.path.dirname(chain[-1]) != chain[-1]:
        chain.append(os.path.dirname(chain[-1]))
    if not os.path.exists(os.path.join(chain[-1], ".git")):
        chain = [cwd]
    project = [os.path.join(f, ".claude") for f in reversed(chain) if os.path.join(f, ".claude") != CLAUDE_DIR]
    enabled = {}
    for base in [CLAUDE_DIR] + project:
        for name in ("settings.json", "settings.local.json"):
            enabled.update(section(read_json(os.path.join(base, name)), "enabledPlugins"))
    installed = section(read_json(os.path.join(CLAUDE_DIR, "plugins", "installed_plugins.json")), "plugins")
    roots = []
    for plugin in sorted(p for p in enabled if enabled[p] is True):
        entries = installed.get(plugin)
        entry = entries[-1] if isinstance(entries, list) and entries else None
        if isinstance(entry, dict) and isinstance(entry.get("installPath"), str):
            roots.append((plugin.split("@")[0] + ":", os.path.join(entry["installPath"], "skills")))
    return roots + [("", os.path.join(base, "skills")) for base in project + [CLAUDE_DIR]]


def collect(cwd, parse):
    """({name: description}, notes). What cannot be read becomes a note, never a silent gap."""
    skills, notes = {}, []
    for prefix, root in skill_roots(cwd):
        try:
            folders = sorted(os.listdir(root))
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError:
            notes.append("cannot list %s" % root)
            continue
        for folder in folders:
            path, name = os.path.join(root, folder), prefix + folder
            if folder.startswith(".") or not (os.path.isdir(path) or os.path.islink(path)):
                continue
            file = os.path.join(path, "SKILL.md")
            try:
                if not os.path.isfile(file):  # a pipe would wait forever
                    raise OSError("not a regular file")
                with open(file, encoding="utf-8-sig") as fh:
                    head = parse(fh.read())[0] or {}
            except (OSError, ValueError):
                if os.path.islink(path) or os.path.lexists(file):
                    notes.append("%s: SKILL.md is not readable" % name)
                continue
            skills.pop(name, None)
            if head.get("disable-model-invocation", "").lower() != "true":
                skills[name] = head.get("description", "")
    return skills, notes


def pages(skills, notes):
    lines = ["%s: %s" % item for item in sorted(skills.items())] + ["(Note: %s)" % n for n in notes]
    out, size = [[]], 0
    for line in lines or ["(No skills found.)"]:
        line = " ".join(line.split())[:LINE_CHARS]  # one line each: no description can fake another skill
        if out[-1] and size + len(line) + 1 > PAGE_CHARS:
            out.append([])
            size = 0
        out[-1].append(line)
        size += len(line) + 1
    return ["\n".join(page) for page in out]


def index(page):
    parse = load_parser()
    if not parse:
        print("skill-finder needs the skill skill-audit in %s. Run install.sh again."
              % os.path.join(CLAUDE_DIR, "skills"), file=sys.stderr)
        return 2
    try:
        cwd = os.getcwd()
    except OSError:  # the folder was deleted meanwhile
        cwd = os.path.dirname(CLAUDE_DIR)
    found = pages(*collect(cwd, parse))
    if page not in [str(n + 1) for n in range(len(found))]:
        print("No page %s, there are %d." % (page, len(found)), file=sys.stderr)
        return 2
    text = "Page %s of %d\n%s\n" % (page, len(found), found[int(page) - 1])
    sys.stdout.buffer.write(text.encode("utf-8", "replace"))
    return 0


def hint():
    """No hint for commands and background notifications. An error never holds up a message."""
    try:
        prompt = json.load(sys.stdin.buffer)["prompt"].strip()
    except Exception:
        return 0
    if os.environ.get("SKILL_FINDER", "").lower() != "off" and prompt \
            and not prompt.startswith(("/", "!")) and "<task-notification>" not in prompt:
        print(HINT)
    return 0


def only_index():
    """The agent reads descriptions written by strangers, so it gets one command and nothing else."""
    try:
        call = json.load(sys.stdin.buffer)
        allowed = call["tool_name"] == "Bash" \
            and re.fullmatch(re.escape(COMMAND) + "[0-9]{1,2}", call["tool_input"]["command"])
    except Exception:
        allowed = False
    if not allowed:
        print("Only this command is allowed: %s<page>" % COMMAND, file=sys.stderr)
        return 2
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow"}}))
    return 0


def main(args):
    if args == ["hint"]:
        return hint()
    if args == ["only-index"]:
        return only_index()
    if len(args) == 2 and args[0] == "index":
        return index(args[1])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
