#!/usr/bin/env python3
"""format-on-edit: a Claude Code PostToolUse hook that formats the edited file.

Usage in a project's .claude/settings.local.json, with YOUR formatter:

  {"hooks": {"PostToolUse": [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command", "timeout": 40,
    "command": "[ ! -f \\"$HOME/.claude/hooks/format-on-edit.py\\" ] || python3 \\"$HOME/.claude/hooks/format-on-edit.py\\" 'node_modules/.bin/prettier --write --ignore-unknown'"}]}]}}

The file test matters: python3 ends with 2 for a missing script, and Claude
would get that as an error after every edit.

The command runs in the project folder, without a shell, with the absolute path
of the edited file as its last argument. Files outside the project and in .git
or node_modules are left alone. If the formatter changed the file, Claude is
told. If it fails, Claude gets its last lines. If it is missing or takes too
long, you get a message. A formatter that is stopped while it writes can leave
an incomplete file.

Options before the command:
  --only PATTERN     only files whose name or path in the project matches, such
                     as '*.py' or 'src/*.ts' (* also matches /). Repeatable.
  --timeout SECONDS  default 30. Keep the hook's own timeout a little higher.
Python 3.9+, macOS and Linux, standard library only.
"""
import fnmatch
import json
import os
import shlex
import signal
import subprocess
import sys
import tempfile

TOOLS = ("Edit", "Write", "MultiEdit")
SKIP = {".git", "node_modules"}
LINES, CHARS = 20, 2000


def parse(argv):
    """Returns (patterns, seconds, command as a list)."""
    only, seconds = [], 30.0
    while len(argv) > 1 and argv[0] in ("--only", "--timeout"):
        if argv[0] == "--only":
            only.append(argv[1])
        else:
            seconds = float(argv[1])
        argv = argv[2:]
    command = shlex.split(argv[0]) if len(argv) == 1 else []
    if not command or command[0].startswith("-"):
        raise ValueError("give it exactly one command in quotes, after the options")
    if not 0 < seconds < 86400:
        raise ValueError("--timeout needs a number of seconds above 0")
    return only, seconds, command


def edited_file(data, root, only):
    """The edited file as (real path, path inside the project), or None to leave it alone."""
    path = (data.get("tool_input") or {}).get("file_path")
    if data.get("tool_name") not in TOOLS or not path or isinstance(data.get("tool_response"), str):
        return None  # a string as response is the error text of a failed call
    path = os.path.realpath(path)
    name = os.path.relpath(path, root)
    parts = name.split(os.sep)
    if parts[0] == os.pardir or not os.path.isfile(path) or SKIP.intersection(p.lower() for p in parts):
        return None
    if only and not any(fnmatch.fnmatch(n, pattern) for n in (name, parts[-1]) for pattern in only):
        return None
    return path, name


def read(path):
    try:
        with open(path, "rb") as fh:
            return fh.read()
    except OSError:
        return None


def run(command, cwd, seconds):
    """Returns (exit code or None after a timeout, last lines of the output)."""
    with tempfile.TemporaryFile() as out:
        proc = subprocess.Popen(command, cwd=cwd, stdin=subprocess.DEVNULL,
                                stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
        # Claude Code ends a hook that takes too long with SIGTERM: take the formatter along
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
        code = None
        try:
            code = proc.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            pass
        finally:
            if code is None:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except OSError:
                    pass
                proc.wait()
        size = out.seek(0, os.SEEK_END)
        out.seek(max(0, size - CHARS))
        text = out.read().decode("utf-8", "replace")
    return code, "\n".join(text.splitlines()[-LINES:])


def main(argv):
    only, seconds, command = parse(argv)
    data = json.loads(sys.stdin.buffer.read())
    root = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd())
    found = edited_file(data, root, only)
    if not found:
        return 0
    path, name = found
    program = command[0]
    before = read(path)
    problem = None
    try:
        code, tail = run(command + [path], root, seconds)
        if code is None:
            problem = "'%s' took longer than %g seconds on %s and was stopped." % (program, seconds, name)
        elif code in (126, 127):  # what env and sh return for a program they cannot start
            problem = "could not start '%s': %s" % (program, tail or "exit %d" % code)
    except OSError as exc:
        code, problem = None, "could not start '%s': %s. Is it installed?" % (program, exc.strerror)
    changed = ""
    if read(path) != before:
        changed = "The formatter changed %s after this edit. The file on disk now differs from the text you wrote." % name
    if code and not problem:
        sys.stderr.write("format-on-edit: '%s' fails on %s (exit %d). The edit itself was saved. %s\n\n%s\n"
                         % (program, name, code, changed, tail))
        return 2
    answer = {}
    if problem:
        answer["systemMessage"] = "format-on-edit: " + problem
    if changed:
        answer["hookSpecificOutput"] = {"hookEventName": "PostToolUse", "additionalContext": "format-on-edit: " + changed}
    if answer:
        print(json.dumps(answer))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as exc:  # never disturb the session because of the hook itself
        print(json.dumps({"systemMessage": "format-on-edit did not run: %s. Nothing was formatted." % exc}))
        sys.exit(0)
