#!/usr/bin/env python3
"""stop-check: a Claude Code Stop hook that runs your project's check.

Usage in a project's .claude/settings.local.json, with YOUR command:

  {"hooks": {"Stop": [{"hooks": [{"type": "command", "timeout": 310,
    "command": "[ ! -f \\"$HOME/.claude/hooks/stop-check.py\\" ] || python3 \\"$HOME/.claude/hooks/stop-check.py\\" 'npm run typecheck'"}]}]}}

The file test matters: python3 ends with 2 for a missing script, and 2 would
keep Claude working.

When Claude wants to finish, the command runs in the project folder. If it
fails, Claude gets the last lines and continues once. If it is still red after
that, you see a message and Claude stops. The same state of a git repository is
checked only once. If it was red, you see the message again. Ignored files and changes
outside the folder's repository do not count as a new state.

Option: --timeout SECONDS before the command (default 300). Keep the hook's own
timeout a little higher. A command that takes too long is stopped and reported
to you as "not verified". Python 3.9+, macOS and Linux, standard library only.
"""
import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile

LINES, CHARS = 30, 4000


def git(cwd, *args):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    try:
        done = subprocess.run(["git", "-C", cwd, "-c", "core.fsmonitor=false"] + list(args), env=env,
                              stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def fingerprint(cwd):
    """Hash of the folder, the commit and all uncommitted content, or None."""
    top = git(cwd, "rev-parse", "--show-toplevel")
    if top is None:
        return None
    top = os.fsdecode(top).rstrip("\n")
    head = git(top, "rev-parse", "--verify", "--quiet", "HEAD")
    if head is None:  # no commit yet
        return None
    diff = git(top, "diff", "HEAD", "--binary", "--no-ext-diff", "--no-textconv")
    names = git(top, "ls-files", "--others", "--exclude-standard", "-z")
    if diff is None or names is None:
        return None
    total = hashlib.sha256()
    for part in (os.fsencode(cwd), head, diff):
        total.update(hashlib.sha256(part).digest())
    for name in sorted(names.split(b"\0")):
        if name:
            path = os.path.join(os.fsencode(top), name)
            try:
                info = os.lstat(path)
            except OSError:
                continue
            total.update(hashlib.sha256(b"%s\0%d\0%d" % (name, info.st_size, info.st_mtime_ns)).digest())
    return total.hexdigest()


def state_file(cwd, command):
    out = git(cwd, "rev-parse", "--absolute-git-dir")
    name = "kit-stop-check-" + hashlib.sha256(command.encode()).hexdigest()[:12]
    return os.path.join(os.fsdecode(out).rstrip("\n"), name) if out else None


def run_check(command, cwd, seconds):
    """Returns (exit code or None after a timeout, last lines of the output)."""
    with tempfile.TemporaryFile() as out:
        proc = subprocess.Popen(command, shell=True, cwd=cwd, stdin=subprocess.DEVNULL,
                                stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
        # Claude Code ends a hook that takes too long with SIGTERM: take the check along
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


def tell_user(text):
    print(json.dumps({"systemMessage": text}))


def main(argv):
    seconds = 300.0
    if argv[:1] == ["--timeout"]:
        seconds, argv = float(argv[1]), argv[2:]
    if len(argv) != 1 or not argv[0].strip():
        tell_user("stop-check: give it exactly one command in quotes. Nothing was checked.")
        return 0
    command = argv[0]
    data = json.loads(sys.stdin.read())
    cwd = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    store = state_file(cwd, command)
    before = fingerprint(cwd) if store else None
    if before:
        try:
            with open(store, encoding="ascii") as fh:
                last = fh.read()
        except (OSError, ValueError):
            last = ""
        if last == before + " green":
            return 0
        if last == before + " red":
            tell_user("stop-check: '%s' still fails, and nothing has changed since the last run." % command)
            return 0
    code, tail = run_check(command, cwd, seconds)
    if code is None:
        tell_user("stop-check: '%s' took longer than %g seconds. This state is not verified." % (command, seconds))
        return 0
    if before and before == fingerprint(cwd):  # files edited meanwhile were not checked
        try:
            with open(store, "w", encoding="ascii") as fh:
                fh.write(before + (" red" if code else " green"))
        except OSError:
            pass
    if code == 0:
        return 0
    if data.get("stop_hook_active"):
        tell_user("stop-check: '%s' still fails (exit %d)." % (command, code))
        return 0
    sys.stderr.write(
        "The project check '%s' fails (exit %d). Fix the cause, not the check. If it failed before "
        "your change or you cannot fix it, say so plainly.\n\n%s\n" % (command, code, tail))
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as exc:  # never trap the session because of the hook itself
        tell_user("stop-check did not run: %s. Nothing was checked." % exc)
        sys.exit(0)
