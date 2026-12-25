"""Tests for format-on-edit.py, with small stand-in formatters."""
import json
import os
import shlex
import subprocess
import sys
import tempfile
import time
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "format-on-edit.py")
# Turns the file into upper case and logs its folder and arguments.
FORMATTER = """import json, os, sys
with open(os.path.join(os.path.dirname(__file__), "log"), "a") as fh:
    fh.write(json.dumps([os.getcwd()] + sys.argv[1:]) + "\\n")
with open(sys.argv[-1], encoding="utf-8") as fh:
    text = fh.read()
if text != text.upper():
    with open(sys.argv[-1], "w", encoding="utf-8") as fh:
        fh.write(text.upper())
"""


class FormatOnEdit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = os.path.realpath(tmp.name)
        self.project = os.path.join(self.base, "my project")
        os.mkdir(self.project)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_")}
        self.env["CLAUDE_PROJECT_DIR"] = self.project
        self.formatter = self.python(FORMATTER)

    def python(self, code):
        """A command that runs this Python code."""
        path = os.path.join(self.base, "formatter-%d.py" % len(os.listdir(self.base)))
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(code)
        return shlex.join([sys.executable, "-B", path])

    def write(self, name, text="text\n"):
        path = os.path.join(self.project, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def hook_input(self, path, **fields):
        return json.dumps(dict({"hook_event_name": "PostToolUse", "tool_name": "Edit", "cwd": self.project,
                                "tool_input": {"file_path": path}, "tool_response": {"filePath": path}}, **fields))

    def hook(self, path, *args, raw=None, **fields):
        return subprocess.run([sys.executable, "-B", HOOK] + list(args or [self.formatter]),
                              input=self.hook_input(path, **fields) if raw is None else raw,
                              env=self.env, cwd=self.base, capture_output=True, text=True, timeout=30)

    def calls(self):
        try:
            with open(os.path.join(self.base, "log"), encoding="utf-8") as fh:
                return [json.loads(line) for line in fh]
        except OSError:
            return []

    def assertSilent(self, done):
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))

    def assertUserSees(self, text, done):
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertIn(text, json.loads(done.stdout)["systemMessage"])

    def test_formats_only_the_edited_file_and_tells_claude(self):
        path, other = self.write("src/a.txt"), self.write("src/b.txt")
        done = self.hook(path, self.formatter + " --write 'two words'")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual((self.read(path), self.read(other)), ("TEXT\n", "text\n"))
        self.assertEqual(self.calls(), [[self.project, "--write", "two words", path]])
        out = json.loads(done.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "PostToolUse")
        self.assertIn("src/a.txt", out["additionalContext"])

    def test_silent_when_nothing_changed(self):
        self.assertSilent(self.hook(self.write("a.txt", "TEXT\n")))
        self.assertEqual(len(self.calls()), 1)

    def test_write_and_multiedit_and_cwd_without_project_dir(self):
        del self.env["CLAUDE_PROJECT_DIR"]
        for tool in ("Write", "MultiEdit"):
            path = self.write("a.txt")
            self.hook(path, tool_name=tool)
            self.assertEqual(self.read(path), "TEXT\n")
        self.assertEqual(self.calls()[0][0], self.project)

    def test_only_limits_the_files(self):
        only = ["--only", "*.py", "--only", "web/*.ts"]
        for name, wanted in (("a.py", True), ("deep/er/b.py", True), ("web/c.ts", True), ("c.ts", False), ("a.pyc", False)):
            with self.subTest(name):
                path = self.write(name)
                self.hook(path, *only, self.formatter)
                self.assertEqual(self.read(path), "TEXT\n" if wanted else "text\n")

    def test_unusual_names(self):
        for name in ("with space.txt", "\u00dcbung/\u00e4.txt", "-rf", "--write.txt", "$(touch x);'\".txt", "a\nb.txt"):
            with self.subTest(name):
                path = self.write(name)
                self.assertEqual(self.hook(path).returncode, 0)
                self.assertEqual(self.read(path), "TEXT\n")
        self.assertFalse(os.path.exists(os.path.join(self.project, "x")))

    def test_files_that_are_left_alone(self):
        outside = os.path.join(self.base, "my project 2", "a.txt")
        os.mkdir(os.path.dirname(outside))
        with open(outside, "w", encoding="utf-8") as fh:
            fh.write("text\n")
        link = os.path.join(self.project, "link.txt")
        os.symlink(outside, link)
        paths = [outside, link, os.path.join(self.project, "..", "my project 2", "a.txt")]
        paths += [self.write(name) for name in (".git/config", ".GIT/config", "Node_Modules/a.js", "node_modules/a/b.js", "packages/x/node_modules/c.js")]
        fifo = os.path.join(self.project, "fifo")
        os.mkfifo(fifo)
        for path in paths + [fifo, self.project, os.path.join(self.project, "gone.txt")]:
            with self.subTest(path):
                self.assertSilent(self.hook(path))
        self.assertEqual(self.calls(), [])

    def test_calls_that_edited_nothing(self):
        path = self.write("a.txt")
        self.assertSilent(self.hook(path, tool_name="Read"))
        self.assertSilent(self.hook(path, tool_response="Error: string not found"))
        self.assertSilent(self.hook(None))
        self.assertEqual(self.calls(), [])

    def test_project_reached_through_a_symlink(self):
        alias = os.path.join(self.base, "alias")
        os.symlink(self.project, alias)
        self.env["CLAUDE_PROJECT_DIR"] = alias
        path = self.write("a.txt")
        self.hook(os.path.join(alias, "a.txt"))
        self.assertEqual(self.read(path), "TEXT\n")

    def test_failure_goes_to_claude_shortened(self):
        path = self.write("a.txt")
        done = self.hook(path, self.python("print('early\\n' * 500 + 'x' * 9000 + '\\nline 7: broken'); raise SystemExit(3)"))
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertIn("a.txt", done.stderr)
        self.assertIn("exit 3", done.stderr)
        self.assertIn("line 7: broken", done.stderr)
        self.assertNotIn("early", done.stderr)
        self.assertLess(len(done.stderr), 2500)
        self.assertNotIn("now differs", done.stderr)

    def test_failure_with_many_short_lines(self):
        done = self.hook(self.write("a.txt"), self.python("print(*range(100), sep='\\n'); raise SystemExit(1)"))
        self.assertIn("\n99\n", done.stderr)
        self.assertNotIn("\n50\n", done.stderr)

    def test_failure_after_a_change_says_so(self):
        done = self.hook(self.write("a.txt"), self.python(FORMATTER + "sys.exit('one rule is left')\n"))
        self.assertEqual(done.returncode, 2)
        self.assertIn("one rule is left", done.stderr)
        self.assertIn("now differs", done.stderr)

    def test_missing_program_goes_to_the_user(self):
        path = self.write("a.txt")
        for command in ("no-such-formatter --write", "node_modules/.bin/none", "/usr/bin/env no-such-formatter"):
            with self.subTest(command):
                self.assertUserSees("could not start", self.hook(path, command))

    def test_program_path_is_relative_to_the_project(self):
        path = self.write("a.txt")
        tool = self.write("node_modules/.bin/fmt", '#!/bin/sh\necho formatted > "$1"\n')
        self.assertUserSees("could not start", self.hook(path, "node_modules/.bin/fmt"))  # not executable
        os.chmod(tool, 0o755)
        self.assertEqual(self.hook(path, "node_modules/.bin/fmt").returncode, 0)
        self.assertEqual(self.read(path), "formatted\n")

    def test_timeout_goes_to_the_user_and_ends_children(self):
        path, late = self.write("a.txt"), os.path.join(self.base, "late")
        # empties the file, then hangs with a child process
        slow = shlex.join(["sh", "-c", ': > "$0"; (sleep 1; touch %s) & wait' % shlex.quote(late)])
        done = self.hook(path, "--timeout", "0.5", slow)
        self.assertUserSees("longer than 0.5 seconds", done)
        # it was cut off while writing: Claude has to know
        self.assertIn("now differs", json.loads(done.stdout)["hookSpecificOutput"]["additionalContext"])
        time.sleep(1.2)
        self.assertFalse(os.path.exists(late))

    def test_ending_the_hook_ends_the_formatter(self):
        path, late = self.write("a.txt"), os.path.join(self.base, "late")
        begun = os.path.join(self.base, "begun")
        command = shlex.join(["sh", "-c", "touch %s; sleep 1; touch %s" % (shlex.quote(begun), shlex.quote(late))])
        proc = subprocess.Popen([sys.executable, "-B", HOOK, command], stdin=subprocess.PIPE, env=self.env, text=True)
        proc.stdin.write(self.hook_input(path))
        proc.stdin.close()
        for _ in range(100):
            if os.path.exists(begun):
                break
            time.sleep(0.05)
        self.assertTrue(os.path.exists(begun))
        proc.terminate()
        proc.wait(timeout=5)
        time.sleep(1.2)
        self.assertFalse(os.path.exists(late))

    def test_mistakes_are_visible_and_never_block(self):
        path, fmt = self.write("a.txt"), self.formatter
        for args, raw in (([""], None), (["prettier", "--write"], None), ([fmt, "--only", "*.py"], None),
                          (["--only"], None), (["--timeout", "x", fmt], None), (["--timeout", "0", fmt], None),
                          (["--timeout", "nan", fmt], None), (["--onyl", "*.py", fmt], None),
                          (["unclosed 'quote"], None), ([fmt], "no json"), ([fmt], "[]"), ([fmt], "")):
            with self.subTest(args=args, raw=raw):
                self.assertUserSees("format-on-edit", self.hook(path, *args, raw=raw))
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.read(path), "text\n")


if __name__ == "__main__":
    unittest.main()
