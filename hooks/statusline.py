#!/usr/bin/env python3
"""Status line for Claude Code: folder, git branch, model and context use.

Switch it on in ~/.claude/settings.json:
  "statusLine": {"type": "command", "command": "python3 \\"$HOME/.claude/hooks/statusline.py\\""}
"""
import json
import os
import subprocess
import sys


def part(data, *keys):
    for key in keys:
        data = data.get(key) if isinstance(data, dict) else None
    return data


def main():
    try:
        data = json.loads(sys.stdin.read())
    except ValueError:
        data = {}
    cwd = part(data, "workspace", "current_dir") or part(data, "cwd") or os.getcwd()
    out = [os.path.basename(cwd.rstrip("/")) or cwd]
    try:
        branch = subprocess.run(["git", "-C", cwd, "branch", "--show-current"], capture_output=True,
                                text=True, timeout=2).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        branch = ""
    out += [branch] if branch else []
    out += [part(data, "model", "display_name")] if part(data, "model", "display_name") else []
    out = ["".join(c for c in str(x) if c.isprintable()) for x in out]
    used = part(data, "context_window", "used_percentage")
    if isinstance(used, (int, float)):
        color = "31" if used >= 80 else "33" if used >= 70 else "32"
        out.append("\033[%sm%d%% context\033[0m" % (color, used))
    print(" | ".join(out))


if __name__ == "__main__":
    main()
