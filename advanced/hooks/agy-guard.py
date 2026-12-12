#!/usr/bin/env python3
"""Antigravity PreToolUse policy for the optional coding launcher."""
import json
import os
from pathlib import Path
import re
import shlex
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from gemini_privacy import blocked_path

FILE_TOOLS = {"read_file": "Path", "write_file": "Path", "edit_file": "Path",
              "view_file": "AbsolutePath", "write_to_file": "TargetFile",
              "replace_file_content": "TargetFile", "multi_replace_file_content": "TargetFile",
              "list_dir": "DirectoryPath"}
GIT_READ = {"status", "diff", "log", "show", "rev-parse", "ls-files", "blame", "grep", "describe", "shortlog"}
GIT_UNSAFE_ARGS = {"--ext-diff", "--textconv", "--output", "--open-files-in-pager"}
LOCAL_TOOLS = {"ls", "pwd", "rg", "grep", "cat", "head", "tail", "wc", "find",
               "make", "node", "python", "python3", "pytest", "ruff", "cargo", "go", "deno", "bash"}
PACKAGE_TOOLS = {"npm", "pnpm", "yarn", "bun"}
SHELL_CONTROL = re.compile(r"[(){};&|<>\x00-\x1f]")


# Absolute, home-relative or parent paths, also when glued to an option (-f/x, --file=/x).
OUTSIDE = re.compile(r"^(?:-[A-Za-z])?[/~]|=[/~]|(?:^|[/=])\.\.(?:/|$)")


def outside_argument(arg):
    return bool(OUTSIDE.search(arg) or blocked_path(arg) or arg.split("=", 1)[0] == "--pre")


def command_allowed(command):
    if not isinstance(command, str) or any(char in command for char in ("$", "`", "\\", "\n", "\r")):
        return False
    tokens = shlex.split(command)
    if not tokens or any(SHELL_CONTROL.search(token) for token in tokens):
        return False
    program, *args = tokens
    if any(outside_argument(arg) for arg in args):
        return False
    if program == "git":
        return bool(args and args[0] in GIT_READ and all(
            arg.split("=", 1)[0] not in GIT_UNSAFE_ARGS for arg in args[1:]
        ))
    if program in PACKAGE_TOOLS:
        return bool(args and args[0] in {"run", "run-script", "test", "build", "lint", "check"}
                    and (args[0] not in {"run", "run-script"} or len(args) > 1)
                    and not any(re.search(r"deploy|publish|release|upload|remote|migrat|push", arg, re.I)
                                for arg in args[1:]))
    if program in {"cargo", "go", "deno"}:
        return bool(args and args[0] in {"test", "build", "check", "fmt", "clippy", "lint"})
    if program in {"bash", "node", "python", "python3"}:
        return bool(args and (not args[0].startswith("-") or
                    (program in {"python", "python3"} and args[:2] in [
                        ["-m", "unittest"], ["-m", "pytest"], ["-m", "compileall"]
                    ])))
    if program == "find":
        return not any(arg in {"-exec", "-execdir", "-ok", "-okdir", "-delete", "-fprint", "-fprintf"}
                       for arg in args)
    if program == "make":
        return not any(arg.startswith("-") or re.search(r"deploy|publish|release|upload|remote|migrat|push", arg, re.I)
                       for arg in args)
    return program in LOCAL_TOOLS


def workspace_path(root, value):
    candidate = root / value
    path = candidate.resolve()
    if not path.is_relative_to(root) or blocked_path(candidate) or blocked_path(path):
        return None
    return path


def decision(event, root):
    call = event["toolCall"]
    name, args = call["name"], call["args"]
    if "workspacePaths" in event and {Path(path).resolve() for path in event["workspacePaths"]} != {root}:
        return "deny"
    cwd = workspace_path(root, args.get("Cwd") or event.get("cwd") or ".")
    if cwd is None or not cwd.is_dir():
        return "deny"
    if name in FILE_TOOLS:
        path = args[FILE_TOOLS[name]]
        if not isinstance(path, str) or not path:
            return "deny"
        target = workspace_path(root, cwd / path)
        if target is None or target.relative_to(root).parts[:1] == (".agents",):
            return "deny"
        return "allow"
    if name != "run_command" or any(args.get(key) for key in ("BypassSandbox", "RunOutsideSandbox", "IsDaemon")):
        return "deny"
    if args.get("Sandbox") is False:
        return "deny"
    return "allow" if command_allowed(args["CommandLine"]) else "deny"


def main():
    try:
        # Unrelated Antigravity sessions use their normal permission policy.
        root = os.environ.get("STARTER_KIT_CODE_ROOT")
        event = json.load(sys.stdin)
        outcome = decision(event, Path(root).resolve(strict=True)) if root else "allow"
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError):
        outcome = "deny"
    response = {"decision": outcome}
    if outcome == "deny":
        response["reason"] = "Tool call is blocked by the public-worktree coding policy."
    print(json.dumps(response))


if __name__ == "__main__":
    main()
