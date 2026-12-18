"""Tests for the discard-work rule of kit-guard, in real temporary repositories."""
import os
import subprocess
import tempfile

from test_kit_guard import GuardCase, run


def git(repo, *args):
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
    subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.com"] + list(args),
                   check=True, capture_output=True, env=env)


def write(repo, name, text):
    path = os.path.join(repo, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class DiscardWork(GuardCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.top = os.path.realpath(tmp.name)
        self.repo = os.path.join(self.top, "my repo")
        os.mkdir(self.repo)
        git(self.repo, "init", "-q", "-b", "main")
        write(self.repo, "a.txt", "one\n")
        write(self.repo, "src/b.txt", "one\n")
        write(self.repo, ".gitignore", ".env\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "start")
        git(self.repo, "branch", "topic")

    def check(self, blocked=(), allowed=(), cwd=None):
        for cmd in blocked:
            with self.subTest(blocked=cmd):
                self.assertBlocked(run("Bash", {"command": cmd}, cwd=cwd or self.repo), "discard-work", cmd)
        for cmd in allowed:
            with self.subTest(allowed=cmd):
                self.assertAllowed(run("Bash", {"command": cmd}, cwd=cwd or self.repo), cmd)

    def test_clean_tree_allows_everything(self):
        self.check(allowed=[
            "git reset --hard", "git reset --hard HEAD~1", "git checkout -- .", "git checkout .",
            "git restore .", "git clean -fdx", "git stash clear", "git checkout -f topic",
            "git switch --discard-changes topic"])

    def test_changed_tracked_file(self):
        write(self.repo, "a.txt", "two\n")
        self.check(
            blocked=[
                "git reset --hard", "git reset --hard HEAD~1", "git reset -q --hard origin/main",
                "git checkout -- .", "git checkout .", "git checkout a.txt", "git checkout -- a.txt",
                "git checkout HEAD -- a.txt", "git checkout HEAD a.txt", "git checkout topic -- a.txt",
                "git checkout -f topic", "git checkout --force topic", "git switch -f topic",
                "git switch --discard-changes topic", "git restore .", "git restore a.txt",
                "git restore --staged --worktree a.txt", "git restore -SW a.txt",
                "git restore --source=HEAD a.txt", "git restore -s HEAD a.txt",
                "git fetch && git reset --hard origin/main", "bash -c 'git reset --hard'",
                "sudo git reset --hard", "echo $(git reset --hard)"],
            allowed=[
                "git reset", "git reset --soft HEAD~1", "git reset --keep HEAD~1", "git reset a.txt",
                "git checkout topic", "git checkout -b new", "git checkout -b new topic",
                "git checkout --detach", "git checkout -- src", "git checkout src/b.txt",
                "git checkout -p a.txt", "git checkout --ours a.txt", "git switch topic",
                "git restore --staged .", "git restore -S a.txt", "git restore src", "git restore -p a.txt",
                "git clean -fd", "git stash", "git stash -u", "git commit -am 'git reset --hard'",
                "git log --grep 'reset --hard'", "echo git reset --hard", "git status"])

    def test_staged_change(self):
        write(self.repo, "a.txt", "two\n")
        git(self.repo, "add", "a.txt")
        self.check(blocked=["git reset --hard", "git checkout HEAD -- a.txt", "git restore -SW a.txt"],
                   allowed=["git checkout -- a.txt", "git restore a.txt", "git restore --staged a.txt"])

    def test_untracked_and_ignored_files(self):
        write(self.repo, "new.txt", "draft\n")
        write(self.repo, ".env", "X=1\n")
        self.check(
            blocked=["git clean -f", "git clean -fd", "git clean -df .", "git clean --force",
                     "git clean -fdx", "git clean -fX", "git clean -f new.txt"],
            allowed=["git clean -n", "git clean -fdn", "git clean --dry-run -f", "git clean -f src",
                     "git clean -f -e new.txt", "git reset --hard", "git checkout .", "git restore .",
                     "git clean", "git clean -i"])
        os.unlink(os.path.join(self.repo, "new.txt"))
        self.check(blocked=["git clean -fdx", "git clean -xdf"], allowed=["git clean -fd"])

    def test_stash_clear(self):
        write(self.repo, "a.txt", "two\n")
        git(self.repo, "stash")
        self.check(blocked=["git stash clear"],
                   allowed=["git stash list", "git stash pop", "git stash drop", "git reset --hard"])

    def test_finds_the_right_folder(self):
        write(self.repo, "a.txt", "two\n")
        self.check(cwd=self.top,
                   blocked=["git -C 'my repo' reset --hard", "cd 'my repo' && git reset --hard",
                            "cd \"%s\" && git reset --hard" % self.repo,
                            "(cd 'my repo' && git checkout .)", "cd 'my repo/src' && git -C .. restore ."],
                   allowed=["git reset --hard", "git -C missing reset --hard", "cd $SOMEWHERE && git reset --hard",
                            "git -C \"$(pwd)\" reset --hard"])
        self.check(cwd=os.path.join(self.repo, "src"),
                   blocked=["git reset --hard", "git checkout ../a.txt", "cd .. && git restore ."],
                   allowed=["git checkout .", "git restore ."])

    def test_several_folders_in_one_command(self):
        other = os.path.join(self.top, "other")
        os.mkdir(other)
        git(other, "init", "-q")
        write(self.repo, "a.txt", "two\n")
        self.check(cwd=other, blocked=["git reset --hard; cd '../my repo'; git reset --hard"],
                   allowed=["cd '../my repo'; cd ../other; git reset --hard"])

    def test_nothing_is_touched_and_rule_can_be_switched_off(self):
        write(self.repo, "a.txt", "two\n")
        write(self.repo, "new.txt", "draft\n")
        self.check(blocked=["git clean -fdx", "git reset --hard"])
        for name, text in (("a.txt", "two\n"), ("new.txt", "draft\n")):
            with open(os.path.join(self.repo, name), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), text)
        self.assertAllowed(run("Bash", {"command": "git reset --hard"}, "discard-work", cwd=self.repo))

    def test_without_a_folder_nothing_is_blocked(self):
        self.assertAllowed(run("Bash", {"command": "git reset --hard"}))
