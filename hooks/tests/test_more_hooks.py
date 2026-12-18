"""Tests for stop-check.py, statusline.py and the pre-commit template."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HOOKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PRE_COMMIT = os.path.join(HOOKS, "..", "templates", "git-hooks", "pre-commit")


class Repo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = os.path.realpath(tmp.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "CLAUDE_"))}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "t")
        self.git("config", "user.email", "t@example.com")
        self.write("a.txt", "one\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "start")

    def git(self, *args, ok=True):
        done = subprocess.run(["git", "-C", self.dir] + list(args), env=self.env, capture_output=True, text=True)
        if ok:
            self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def write(self, name, text):
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as fh:
            fh.write(text)


class StopCheck(Repo):
    COUNT = "echo run >> .git/runs; "

    def stop(self, *args, active=False, cwd=None, raw=None):
        stdin = raw if raw is not None else json.dumps({"cwd": cwd or self.dir, "stop_hook_active": active})
        return subprocess.run([sys.executable, "-B", os.path.join(HOOKS, "stop-check.py")] + list(args),
                              input=stdin, env=self.env, capture_output=True, text=True, timeout=30)

    def runs(self):
        try:
            with open(os.path.join(self.dir, ".git", "runs"), encoding="utf-8") as fh:
                return len(fh.readlines())
        except OSError:
            return 0

    def test_green_is_silent_and_checked_once(self):
        for _ in range(2):
            done = self.stop(self.COUNT + "true")
            self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))
        self.assertEqual(self.runs(), 1)

    def test_every_kind_of_change_is_a_new_state(self):
        cmd = self.COUNT + "true"
        self.stop(cmd)
        for n, change in enumerate((
                lambda: self.write("a.txt", "two\n"), lambda: self.write("new.txt", "x\n"),
                lambda: self.write("new.txt", "longer\n"), lambda: self.git("add", "-A"),
                lambda: self.git("commit", "-qm", "two")), 2):
            change()
            self.stop(cmd)
            # staging alone moves new.txt from "untracked" to the diff
            self.assertEqual(self.runs(), n)
        self.stop(cmd + " ")
        self.assertEqual(self.runs(), 7)

    def test_red_returns_the_last_lines_once(self):
        cmd = self.COUNT + "seq 1 100; echo broken >&2; exit 3"
        done = self.stop(cmd)
        self.assertEqual(done.returncode, 2)
        self.assertIn("exit 3", done.stderr)
        self.assertIn("broken", done.stderr)
        self.assertIn("\n100\n", done.stderr)
        self.assertNotIn("\n50\n", done.stderr)
        for active in (True, False):  # never silent while it is red
            done = self.stop(cmd, active=active)
            self.assertEqual(done.returncode, 0)
            self.assertIn("still fails", json.loads(done.stdout)["systemMessage"])

    def test_red_that_was_fixed_outside_git_turns_green(self):
        self.write(".gitignore", "installed\n")
        self.assertEqual(self.stop("test -f installed").returncode, 2)
        self.write("installed", "")
        done = self.stop("test -f installed", active=True)
        self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_state_that_changes_during_the_run_is_checked_again(self):
        cmd = self.COUNT + "echo x >> a.txt"
        self.stop(cmd)
        self.stop(cmd)
        self.assertEqual(self.runs(), 2)

    def test_two_checks_do_not_overwrite_each_other(self):
        for _ in range(2):
            self.stop(self.COUNT + "true")
            self.stop(self.COUNT + "true # second")
        self.assertEqual(self.runs(), 2)

    def test_ending_the_hook_ends_the_check(self):
        proc = subprocess.Popen([sys.executable, "-B", os.path.join(HOOKS, "stop-check.py"), "touch started; sleep 3; touch late"],
                                stdin=subprocess.PIPE, env=self.env, text=True)
        proc.stdin.write(json.dumps({"cwd": self.dir}))
        proc.stdin.close()
        for _ in range(100):
            if os.path.exists(os.path.join(self.dir, "started")):
                break
            time.sleep(0.05)
        proc.terminate()
        proc.wait(timeout=5)
        time.sleep(3.5)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "late")))

    def test_second_round_tells_the_user_and_never_loops(self):
        self.assertEqual(self.stop("false").returncode, 2)
        self.write("a.txt", "a failed fix\n")
        done = self.stop("false", active=True)
        self.assertEqual(done.returncode, 0)
        self.assertIn("still fails", json.loads(done.stdout)["systemMessage"])

    def test_second_round_checks_the_fix(self):
        check = "grep -q good a.txt"
        self.assertEqual(self.stop(check).returncode, 2)
        self.write("a.txt", "good\n")
        done = self.stop(check, active=True)
        self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_timeout_is_reported_and_kills_children(self):
        started = time.time()
        done = self.stop("--timeout", "1", "(sleep 4; touch late) & sleep 20")
        self.assertLess(time.time() - started, 4)
        self.assertEqual(done.returncode, 0)
        self.assertIn("not verified", json.loads(done.stdout)["systemMessage"])
        time.sleep(4)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "late")))

    def test_outside_git_it_always_runs(self):
        with tempfile.TemporaryDirectory() as plain:
            for _ in range(2):
                self.assertEqual(self.stop("echo run >> runs; false", cwd=plain).returncode, 2)
            with open(os.path.join(plain, "runs"), encoding="utf-8") as fh:
                self.assertEqual(len(fh.readlines()), 2)

    def test_mistakes_are_visible_and_never_block(self):
        for args, raw in (((), None), (("npm", "test"), None), (("true",), "no json"), (("--timeout", "x", "true"), None)):
            with self.subTest(args=args):
                done = self.stop(*args, raw=raw)
                self.assertEqual(done.returncode, 0)
                self.assertIn("othing was checked", json.loads(done.stdout)["systemMessage"])


class StatusLine(Repo):
    def line(self, data):
        done = subprocess.run([sys.executable, "-B", os.path.join(HOOKS, "statusline.py")], env=self.env,
                              input=data if isinstance(data, str) else json.dumps(data),
                              capture_output=True, text=True, cwd=self.dir, timeout=10)
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual(done.stdout.count("\n"), 1)
        return done.stdout

    def test_full_input(self):
        for used, color in ((10, "32"), (75.4, "33"), (95, "31")):
            out = self.line({"workspace": {"current_dir": self.dir}, "model": {"display_name": "Opus"},
                             "context_window": {"used_percentage": used}})
            self.assertEqual(out, "%s | main | Opus | \033[%sm%d%% context\033[0m\n"
                             % (os.path.basename(self.dir), color, used))

    def test_control_characters_in_names_are_dropped(self):
        out = self.line({"cwd": self.dir, "model": {"display_name": "a\033[2Jb\nc"}})
        self.assertNotIn("\033", out)

    def test_missing_fields(self):
        for data in ("", "[]", {}, {"model": None, "context_window": {"used_percentage": None}}):
            self.assertIn(os.path.basename(self.dir), self.line(data))


class PreCommit(Repo):
    def setUp(self):
        super().setUp()
        target = os.path.join(self.dir, ".git", "hooks", "pre-commit")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy(PRE_COMMIT, target)

    def commit(self):
        self.git("add", "-A", "-f")
        return self.git("commit", "-m", "x", ok=False)

    @unittest.skipUnless(shutil.which("gitleaks"), "gitleaks is not installed")
    def test_key_is_stopped_and_not_printed(self):
        key = "ghp_" + "x7Kq2mWv9RtLz4Ns8PbYc3HdFj6GaEu1ToQi"
        self.write("config.json", '{"github_token": "%s"}\n' % key)
        done = self.commit()
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn(key, done.stdout + done.stderr)
        self.write("config.json", '{"github_token": "from the environment"}\n')
        self.assertEqual(self.commit().returncode, 0)

    def test_env_files(self):
        self.write(".env.production", "A=1\n")
        done = self.commit()
        self.assertNotEqual(done.returncode, 0)
        self.assertIn(".env.production", done.stderr)

    def test_env_files_in_folders_with_unusual_names(self):
        for folder in ("\u00dcbung", "a\tb", 'say "hi"', "my app"):
            with self.subTest(folder):
                os.mkdir(os.path.join(self.dir, folder))
                self.write(folder + "/.env", "A=1\n")
                self.assertIn("environment files", self.commit().stderr)
                self.git("rm", "-rqf", "--cached", ".")
                shutil.rmtree(os.path.join(self.dir, folder))

    @unittest.skipUnless(shutil.which("gitleaks"), "gitleaks is not installed")
    def test_env_example_is_fine(self):
        self.write(".env.example", "A=\n")
        os.mkdir(os.path.join(self.dir, "a\tb"))
        self.write("a\tb/.env.sample", "A=\n")
        self.assertEqual(self.commit().returncode, 0)

    def test_missing_gitleaks_is_not_silent(self):
        bin_dir = os.path.join(self.dir, ".git", "bin")
        os.mkdir(bin_dir)
        for tool in ("git", "grep", "sh"):
            os.symlink(shutil.which(tool), os.path.join(bin_dir, tool))
        self.env["PATH"] = bin_dir
        self.write("b.txt", "x\n")
        done = self.commit()
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("gitleaks is not installed", done.stderr)


if __name__ == "__main__":
    unittest.main()
