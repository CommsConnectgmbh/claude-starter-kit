import importlib.util
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ADVANCED = Path(__file__).resolve().parents[1]
LAUNCHER = ADVANCED / "tools/gemini-code"
HOOK = ADVANCED / "hooks/agy-guard.py"
PYTHON = Path(sys.executable).absolute()


class GeminiCodeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / "source"
        self.worktree = self.root / "linked tree"
        self.remote = self.root / "remote"
        self.home = self.root / "home"
        self.marker = self.home / "invoked.json"
        self.hooks = self.home / ".gemini/config/hooks.json"
        self.hooks.parent.mkdir(parents=True)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.env = {
            "HOME": str(self.home),
            "LC_ALL": "C",
            "PATH": os.pathsep.join((str(self.bin), str(Path(shutil.which("git")).parent), os.defpath)),
        }
        self.git("init", "-q", str(self.repo))
        self.git("-C", str(self.repo), "-c", "user.name=Test", "-c", "user.email=test",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "fixture", "--allow-empty")
        self.git("-C", str(self.repo), "worktree", "add", "-qb", "delegated", str(self.worktree))
        self.git("init", "-q", "--bare", str(self.remote))
        self.git("-C", str(self.repo), "remote", "add", "origin", str(self.remote))
        self.git("-C", str(self.repo), "push", "-q", "origin", "HEAD:refs/heads/control")
        self.register_hook()
        fake = self.bin / "agy"
        fake.write_text(f"""#!{PYTHON}
import json, os, pathlib, subprocess, sys
push = subprocess.run(["git", "push", "origin", "HEAD:refs/heads/blocked"],
                      capture_output=True, text=True)
pathlib.Path.home().joinpath("invoked.json").write_text(json.dumps({{
    "args": sys.argv[1:], "cwd": os.getcwd(), "push": push.returncode,
    "push_error": push.stderr, "secret": "TEST_API_KEY" in os.environ,
    "git_redirect": "GIT_DIR" in os.environ,
}}))
""", encoding="utf-8")
        fake.chmod(0o700)

    def git(self, *args):
        return subprocess.check_output(["git", *args], env=self.env, text=True)

    def register_hook(self, *, enabled=True, command=None):
        config = {"starter-kit-gemini-code": {"enabled": enabled, "PreToolUse": [{
            "matcher": "*",
            "hooks": [{"type": "command", "command": command or shlex.join((str(PYTHON), str(HOOK))),
                       "timeout": 10}],
        }]}}
        self.hooks.write_text(json.dumps(config), encoding="utf-8")

    def launch(self, path=None, task="Implement a public example", options=()):
        env = dict(self.env, TEST_API_KEY="synthetic", GIT_DIR=str(self.remote))
        return subprocess.run([str(PYTHON), str(LAUNCHER), "-C", str(path or self.worktree),
                               *options, task], env=env, capture_output=True, text=True)

    def assert_rejected(self, result, detail):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn(detail, result.stderr)
        self.assertFalse(self.marker.exists(), "agy must not receive the task")

    def test_requires_linked_worktree_root(self):
        self.assert_rejected(self.launch(self.repo), "linked worktree")
        subdir = self.worktree / "nested"
        subdir.mkdir()
        self.assert_rejected(self.launch(subdir), "worktree root")
        self.assert_rejected(self.launch(self.root), "worktree root")

    def test_rejects_sensitive_task(self):
        for task in ("Contact case-holder" + chr(64) + "mail.invalid",
                     "Use IBAN de00 0000 0000 0000 0000 00",
                     "Use API_KEY=" + "a1b2c3d4" * 3, "Read customers/private"):
            with self.subTest(task=task.split()[0]):
                result = self.launch(task=task)
                self.assert_rejected(result, "sensitive")
                self.assertNotIn(task, result.stderr)

    def test_rejects_sensitive_repo_origin(self):
        private = self.root / "customers"
        private.mkdir()
        self.git("-C", str(self.repo), "worktree", "move", str(self.worktree), str(private / "linked"))
        self.assert_rejected(self.launch(private / "linked"), "sensitive")

    def test_requires_active_matching_hook(self):
        self.register_hook(enabled=False)
        self.assert_rejected(self.launch(), "hook")
        self.register_hook(command="true")
        self.assert_rejected(self.launch(), "hook")
        self.hooks.unlink()
        self.assert_rejected(self.launch(), "hook")
        self.hooks.write_text("{", encoding="utf-8")
        self.assert_rejected(self.launch(), "hook")

    def test_rejects_unapproved_model(self):
        self.assert_rejected(self.launch(options=("-m", "auto")), "invalid choice")

    @unittest.skipUnless(sys.platform == "darwin" or sys.platform.startswith("linux"),
                         "launcher supports macOS and Linux")
    def test_launches_in_sandbox_with_child_push_blocked(self):
        for options, model in (((), "neon"), (("-m", "carbon"), "carbon")):
            with self.subTest(model=model):
                result = self.launch(options=options)
                self.assertEqual(result.returncode, 0, result.stderr)
                call = json.loads(self.marker.read_text())
                self.assertEqual(call["cwd"], str(self.worktree))
                self.assertIn("--sandbox", call["args"])
                self.assertNotIn("--dangerously-skip-permissions", call["args"])
                self.assertIn(f"gemini-4-{model}-high", call["args"])
                self.assertFalse(call["secret"])
                self.assertFalse(call["git_redirect"])
                self.assertNotEqual(call["push"], 0)
                self.assertIn("transport 'file' not allowed", call["push_error"])
                refs = self.git("--git-dir", str(self.remote), "for-each-ref", "--format=%(refname)")
                self.assertEqual(refs.splitlines(), ["refs/heads/control"])

    def tool(self, name, args):
        raw = json.dumps({"toolCall": {"name": name, "args": args}})
        result = subprocess.run([str(PYTHON), str(HOOK)], input=raw,
                                env=dict(self.env, STARTER_KIT_CODE_ROOT=str(self.worktree)),
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["decision"]

    def hook(self, command, **args):
        return self.tool("run_command", {"CommandLine": command, **args})

    def test_hook_denies_disallowed_or_ambiguous_commands(self):
        for command in ("git push origin HEAD", "git commit -m test", "git remote -v",
                        "git config --list", "git -C ../source status", "git -c a=b status",
                        "vercel deploy", "pnpm publish", "codex exec hello", "gh pr create",
                        "git status && git push", "echo $(git push)", "sh -c 'git push'",
                        "env git push", "python3 -c 'pass'", "git status\ngit push", ""):
            with self.subTest(command=command):
                self.assertEqual(self.hook(command), "deny")

    def test_hook_denies_paths_outside_the_worktree(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
        spec = importlib.util.spec_from_file_location(
            "agy_guard", Path(__file__).resolve().parents[1] / "hooks/agy-guard.py")
        guard = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(guard)
        for command in ("cat ~/.ssh/id_rsa", "cat /etc/passwd", "head ../../x", "rg key /Users",
                        "cat .env", "git diff --no-index /etc/hosts a", "rg -f/etc/hosts x",
                        "rg --pre sh x", "sed -n p a"):
            self.assertFalse(guard.command_allowed(command), command)
        for command in ("cat src/app.py", "git diff main..HEAD", "rg TODO src"):
            self.assertTrue(guard.command_allowed(command), command)

    def test_hook_denies_external_tools_and_files(self):
        (self.worktree / "outside").symlink_to(self.repo)
        for name, args in (
            ("call_mcp_tool", {"ServerName": "demo", "ToolName": "send"}),
            ("invoke_subagent", {}),
            ("write_file", {"Path": "../source/out.txt"}),
            ("read_file", {"Path": "outside/.git/config"}),
            ("edit_file", {"Path": ".agents/hooks.json"}),
            ("view_file", {"AbsolutePath": ".env.local"}),
        ):
            with self.subTest(name=name):
                self.assertEqual(self.tool(name, args), "deny")
        self.assertEqual(self.tool("write_file", {"Path": "src/example.py"}), "allow")

    def test_hook_uses_sandbox_permission_path(self):
        self.assertEqual(self.hook("git status --short", Cwd=str(self.worktree)), "allow")
        self.assertEqual(self.hook("python3 -m unittest"), "allow")
        self.assertEqual(self.hook("npm run build"), "allow")
        self.assertEqual(self.hook("git status", Cwd=str(self.repo)), "deny")
        self.assertEqual(self.hook("git status", SafeToAutoRun=True), "allow")
        self.assertEqual(self.hook("git status", BypassSandbox=True), "deny")
        self.assertEqual(self.hook("git status", IsDaemon=True), "deny")


if __name__ == "__main__":
    unittest.main()
