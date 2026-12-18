"""Tests for the discard-work rule of kit-guard, in real temporary repositories."""
import os
import subprocess
import tempfile

from test_kit_guard import GuardCase, run


def git(repo, *args, ok=True):
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
    subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.com"] + list(args),
                   check=ok, capture_output=True, env=env)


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
                   allowed=["git checkout -- a.txt", "git restore a.txt", "git restore --staged a.txt",
                            "git restore --source=HEAD a.txt"])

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

    def test_unknown_commit_does_not_switch_the_rule_off(self):
        write(self.repo, "a.txt", "two\n")
        write(self.repo, "$id.tsx", "one\n")
        git(self.repo, "add", "$id.tsx")
        git(self.repo, "commit", "-qm", "route", "--", "$id.tsx")
        write(self.repo, "$id.tsx", "two\n")
        self.check(
            blocked=['git reset --hard "$BASE"', "git reset --hard $(git rev-parse HEAD)", "git reset --har",
                     'git checkout "$BASE" -- a.txt', 'git checkout "$BASE" a.txt', 'git checkout -f "$BASE"',
                     "git switch -f ${BASE}", "git checkout -- '$id.tsx'", "git checkout -- \\$id.tsx",
                     "git checkout -- a.txt $OTHER"],
            allowed=['git checkout "$BRANCH"', 'git checkout -- "$FILE"', "git checkout -- src $FILE"])

    def test_untracked_file_that_the_target_overwrites(self):
        git(self.repo, "checkout", "-q", "topic")
        write(self.repo, "new.txt", "theirs\n")
        git(self.repo, "add", "new.txt")
        git(self.repo, "commit", "-qm", "new")
        git(self.repo, "checkout", "-q", "main")
        self.check(allowed=["git reset --hard topic", "git checkout -f topic"])
        write(self.repo, "new.txt", "my draft\n")
        self.check(
            blocked=["git reset --hard topic", "git checkout -f topic", "git switch -f topic",
                     "git checkout topic -- new.txt", "git checkout topic new.txt", "git checkout topic -- .",
                     "git restore --source=topic new.txt", "git restore -s topic ."],
            allowed=["git reset --hard", "git checkout topic -- src", "git checkout topic", "git restore -s topic src"])

    def test_bringing_back_a_deleted_file_is_fine(self):
        os.unlink(os.path.join(self.repo, "a.txt"))
        back = ["git checkout -- a.txt", "git restore a.txt", "git reset --hard", "git checkout HEAD -- a.txt"]
        self.check(allowed=back)
        git(self.repo, "add", "-A")
        self.check(allowed=["git reset --hard", "git checkout HEAD -- a.txt"])
        write(self.repo, "a.txt", "written again\n")
        self.check(blocked=["git reset --hard", "git checkout HEAD -- a.txt"])

    def test_renamed_file(self):
        git(self.repo, "mv", "a.txt", "c.txt")
        self.check(blocked=["git reset --hard"], allowed=["git checkout -- ."])
        write(self.repo, "c.txt", "one\nmore\n")
        self.check(blocked=["git checkout -- .", "git checkout c.txt"], allowed=["git checkout src"])

    def test_submodule(self):
        other = os.path.join(self.top, "lib")
        os.mkdir(other)
        git(other, "init", "-q")
        write(other, "x.txt", "one\n")
        git(other, "add", "-A")
        git(other, "commit", "-qm", "x")
        git(self.repo, "-c", "protocol.file.allow=always", "submodule", "add", "-q", other, "lib")
        git(self.repo, "commit", "-qm", "lib")
        write(self.repo, "lib/x.txt", "two\n")
        self.check(allowed=["git reset --hard", "git checkout ."], blocked=["git -C lib checkout .", "cd lib && git restore ."])
        self.check(blocked=["git reset --hard --recurse-submodules", "git checkout -f --recurse-submodules"])
        git(self.repo, "config", "submodule.recurse", "true")
        self.check(blocked=["git reset --hard"])

    def test_clean_with_nested_repositories_and_patterns(self):
        nested = os.path.join(self.repo, "nested")
        os.mkdir(nested)
        git(nested, "init", "-q")
        write(nested, "x.txt", "x\n")
        git(nested, "add", "-A")
        git(nested, "commit", "-qm", "x")
        self.check(blocked=["git clean -ffd", "git clean -f -f -d"], allowed=["git clean -fd"])
        write(self.repo, "draft", "x\n")
        write(self.repo, "keep.me", "x\n")
        self.check(blocked=["git clean -f -ekeep.me draft", "git clean -fe keep.me"],
                   allowed=["git clean -f '-edraft' '-ekeep.me'", "git clean -fe draft -e keep.me", "git clean -f $DIR"])

    def test_cd_is_followed_like_a_shell_does(self):
        other = os.path.join(self.top, "other")
        os.mkdir(other)
        git(other, "init", "-q")
        write(self.repo, "a.txt", "two\n")
        self.check(
            blocked=["(cd ../other && true) && git reset --hard", "mkdir -p build && cd build && cd .. && git checkout .",
                     "mkdir build && cd build && git reset --hard", "cd nope; git checkout .",
                     "cd /does/not/exist; git checkout .", "cd ../other | cat; git reset --hard",
                     "(cd ../other; (cd '../my repo'; git reset --hard))", "X=$(cd ../other && pwd); git reset --hard"],
            allowed=["(cd ../other && git reset --hard)", "cd ../other && (git reset --hard)",
                     "cd ../other && echo $(git reset --hard)"])
        self.check(cwd=other, blocked=["cd '../my repo' && echo $(git reset --hard)", "cd '../my repo' && X=$(git reset --hard)",
                                       "cd '../my repo' && (true; git reset --hard) | cat"],
                   allowed=["(cd '../my repo'); git reset --hard"])

    def test_force_checkout_of_single_paths(self):
        write(self.repo, "a.txt", "two\n")
        self.check(blocked=["git checkout -f -- a.txt", "git checkout -f", "git checkout -fB x topic"],
                   allowed=["git checkout -f -- src", "git checkout -f HEAD -- src"])

    def test_merge_conflict(self):
        for branch in ("topic", "main"):
            git(self.repo, "checkout", "-q", branch)
            write(self.repo, "a.txt", branch + "\n")
            git(self.repo, "commit", "-qam", branch)
        git(self.repo, "merge", "topic", ok=False)  # stops with a conflict
        self.check(blocked=["git reset --hard", "git checkout HEAD -- a.txt"],
                   allowed=["git checkout --ours a.txt", "git checkout --theirs -- a.txt", "git merge --abort"])

    def test_branch_that_exists_only_on_the_remote(self):
        clone = os.path.join(self.top, "clone")
        git(self.top, "clone", "-q", self.repo, clone)
        write(clone, "a.txt", "two\n")
        self.check(cwd=clone, blocked=["git checkout -f topic", "git switch -f topic", "git checkout --forc topic",
                                       "git switch --discard topic"], allowed=["git checkout topic"])

    def test_previous_branch_and_file_in_the_way_of_a_folder(self):
        git(self.repo, "checkout", "-q", "topic")
        write(self.repo, "new/x.txt", "theirs\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "new")
        git(self.repo, "checkout", "-q", "main")
        write(self.repo, "new", "my draft\n")
        self.check(blocked=["git reset --hard topic", "git switch -f -", "git checkout -f -"])
        git(self.repo, "config", "diff.relative", "true")
        self.check(cwd=os.path.join(self.repo, "src"), blocked=["git reset --hard topic"])

    def test_rename_that_only_changes_case(self):
        git(self.repo, "mv", "-f", "a.txt", "A.txt")
        git(self.repo, "commit", "-qm", "case")
        self.check(allowed=["git checkout -f topic", "git reset --hard topic"])

    def test_top_folder_through_a_substitution(self):
        write(self.repo, "a.txt", "two\n")
        self.check(cwd=os.path.join(self.repo, "src"), allowed=["git checkout ."], blocked=[
            'cd "$(git rev-parse --show-toplevel)" && git checkout .', "cd $(git rev-parse --show-toplevel); git restore .",
            'git -C "$(git rev-parse --show-toplevel)" checkout .'])

    def test_unknown_folder_becomes_known_again(self):
        write(self.repo, "a.txt", "two\n")
        self.check(cwd=self.top, blocked=["cd $D; cd '%s' && git reset --hard" % self.repo], allowed=["cd $D; git reset --hard"])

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
