#!/usr/bin/env python3
"""kit-guard: a small Claude Code PreToolUse hook.

Reads the hook JSON from stdin. Exit 0 allows (no output). Exit 2 blocks and
prints one short reason, naming the rule id, on stderr. Malformed input,
unknown tools, unexpected types and shell text that cannot be parsed always
exit 0.

Rules and what they cover:
  no-verify      Bash: --no-verify on git commit, push, merge, rebase, am, pull;
                 commit -n and am -n; git -c core.hooksPath=...; git config
                 core.hooksPath set to an empty or absolute path.
  force-push     Bash: git push with --force, -f, --mirror or a +refspec
                 (--force-with-lease and --force-if-includes are fine).
  pipe-to-shell  Bash: curl or wget piped into sh, bash, zsh, dash, ksh, python,
                 node, perl or ruby that reads its program from stdin;
                 bash -c "$(curl ...)", bash <(curl ...), bash < <(curl ...),
                 bash <<< "$(curl ...)", source <(curl ...),
                 eval "$(curl ...)", if the download starts the program text.
  discard-work   Bash: git reset --hard, checkout and restore of files,
                 checkout -f, switch -f, clean -f and stash clear, but only if
                 uncommitted work, untracked files or stashes would be lost.
  linter-config  Edit/Write/MultiEdit: changing an EXISTING linter or
                 formatter config or ignore file. Creating one is allowed.

The guard also looks behind ; && || and newlines, into ( ), { }, $( ), backticks
and bash -c '...', and behind sudo, env, command, time, nohup, exec, nice and
timeout. The promise is exactly what the tests in hooks/tests cover, above all
the matrix in EveryFormInTheHeader. Other spellings may pass.

Everything else is allowed. This is a guard rail against habits, not a sandbox:
there are always other ways to write a command. Examples that pass: aliases,
scripts and files, xargs, find -exec, ssh, docker, env -S, sudo -s, su, other
interpreters, rare interpreter options with a separate value, heredoc bodies,
environment switches such as HUSKY=0, text with unbalanced quotes. For
discard-work also: rm and other git commands, git status failing or taking
longer than 3 seconds (very large repositories), conflicts resolved with --ours
or --theirs, work created earlier in the same line, files or folders named
through a variable, {a,b} or $( ) other than $(git rev-parse --show-toplevel),
--pathspec-from-file, --git-dir, --work-tree, env -C, pushd,
clean.requireForce=false. It can stop too much after a git clone or git worktree
add in the same line: use two commands.

Switch off: set KIT_GUARD_OFF to a comma separated list of rule ids, for
example KIT_GUARD_OFF=force-push,linter-config, or to "all".

Python 3.9+, standard library only, no network. The only program it starts is
git, read-only, to see whether work would be lost.
"""
import json
import os
import subprocess
import sys

MESSAGES = {
    "no-verify": "do not skip git hooks (--no-verify, commit -n, core.hooksPath). "
                 "Fix what the hook reports, then commit normally.",
    "force-push": "do not force-push (--force, -f, --mirror, +refspec). "
                  "Use --force-with-lease, or ask the user to run it.",
    "pipe-to-shell": "do not run a download directly in a shell or interpreter. "
                     "Download to a file, read it, then run it.",
    "discard-work": "this would delete uncommitted changes, untracked files or stashes for good. "
                    "Look at git status first. Commit or run git stash -u as a separate command, "
                    "name single files you created yourself, or ask the user.",
    "linter-config": "do not change an existing linter/formatter config. "
                     "Fix the code instead, or ask the user to change the config.",
}

VARIABLE = "\1"  # stands for the $ of a variable the shell would expand
MAX_NEST = 30  # nesting of $( ) and backticks; deeper input is not inspected
STDIN_PATHS = ("/dev/stdin", "/dev/fd/0", "/proc/self/fd/0")
SHELLS = {"sh", "bash", "zsh", "dash", "ksh"}
# Words that only introduce a command (when unquoted).
KEYWORDS = {"if", "then", "elif", "else", "do", "while", "until", "!", "{"}
# Wrapper programs: (options with a separate value, positional words to skip).
WRAPPERS = {
    "env": ({"-u", "-C", "-S", "--unset", "--chdir", "--split-string"}, 0),
    "sudo": ({"-u", "-g", "-h", "-p", "-C", "-D", "-R", "-T", "-U", "-r", "-t", "--user", "--group", "--host",
              "--prompt", "--close-from", "--chdir", "--chroot", "--command-timeout", "--other-user",
              "--role", "--type"}, 0),
    "command": (set(), 0),
    "time": ({"-f", "-o", "--format", "--output"}, 0),
    "nohup": (set(), 0),
    "exec": ({"-a"}, 0),
    "nice": ({"-n", "--adjustment"}, 0),
    "timeout": ({"-s", "-k", "--signal", "--kill-after"}, 1),  # 1 = the duration
}
NO_VERIFY_SUBS = {"commit", "push", "merge", "rebase", "am", "pull"}
# git options (long) whose value is the next token; short letters per subcommand.
VALUE_LONG = {
    "--message", "--file", "--reuse-message", "--reedit-message", "--author",
    "--date", "--template", "--cleanup", "--fixup", "--trailer",
    "--pathspec-from-file", "--push-option", "--repo", "--receive-pack", "--exec",
}
VALUE_SHORT = {"commit": "mFCct", "merge": "mF", "tag": "mFu", "push": "o"}
READ_FLAGS = {"--get", "--get-all", "--get-regexp", "--get-urlmatch", "--unset",
              "--unset-all", "-l", "--list", "--show-origin", "--show-scope"}
CONFIG_VALUE_OPTS = {"-f", "--file", "--blob", "--type", "--default"}

# Interpreter table: (letters meaning "program given inline", long inline
# options, options with a value). Shells: see shell_source.
INTERPRETERS = {
    "python": ("cm", set(), {"-W", "-X"}),
    "node": ("epc", {"--eval", "--print", "--check"},
             {"-r", "--require", "--import", "--loader", "--experimental-loader"}),
    "perl": ("eE", set(), set()),
    "ruby": ("e", set(), set()),
}

LINTER_NAMES = {
    "biome.json", "biome.jsonc", ".ruff.toml", "ruff.toml", ".shellcheckrc",
    ".flake8", ".golangci.yml", ".golangci.yaml", ".swiftlint.yml",
    ".eslintignore", ".prettierignore", ".stylelintignore", ".markdownlintignore",
}
# name or name.<anything>
LINTER_STEMS = (".eslintrc", "eslint.config", ".prettierrc", "prettier.config",
                ".stylelintrc", "stylelint.config")
EDIT_TOOLS = {"Edit", "Write", "MultiEdit"}


# ---------------------------------------------------------------- bash parsing

class Word(str):
    """A shell word: its text after quote removal, plus how it was written.
    Each command substitution or <( ) in it is a "\\0" in the text and a
    parsed level in .subs."""

    def __new__(cls, text, plain, subs):
        word = str.__new__(cls, text)
        word.plain = plain  # no quotes, escapes or substitutions
        word.subs = subs
        return word


class Cmd(list):
    """One simple command (a list of Words). .stdin holds the targets of
    `< file`, `< <(...)` and `<<< word` redirections, .group the numbers of the
    ( ) around it."""
    stdin = ()
    group = ()


def skip_heredocs(s, i, pending):
    """Skip heredoc bodies that start at s[i]; returns the index after them."""
    for delim, strip in pending:
        while i < len(s):
            j = s.find("\n", i)
            line = s[i:len(s) if j < 0 else j]
            i = len(s) if j < 0 else j + 1
            if (line.lstrip("\t") if strip else line) == delim:
                break
    return i


class Lexer:
    """Small shell lexer. parse() returns a level: a list of pipelines, each a
    list of commands, each a list of Words. Every nested level ($( ), backticks,
    <( )) is also appended to the shared `found` list."""

    def __init__(self, s, found, depth=0):
        if depth > MAX_NEST:
            raise ValueError("nested too deep")
        self.s, self.found, self.depth, self.i = s, found, depth, 0

    # -- word and command bookkeeping
    def reset_word(self):
        self.buf, self.started, self.plain, self.subs = [], False, True, []

    def add(self, text, plain=True):
        self.buf.append(text)
        self.started = True
        self.plain = self.plain and plain

    def end_word(self):
        if self.started:
            word = Word("".join(self.buf), self.plain and not self.subs, self.subs)
            if self.drop:  # target of a redirection
                if self.drop_in:
                    self.cmd.stdin += (word,)
                self.drop = self.drop_in = False
            else:
                self.cmd.append(word)
                self.cont = False
            self.reset_word()

    def sep(self, kind, cont=False):
        """kind: 'seq' (; && || & newline), 'pipe' (| |&), 'paren' (open a
        group) or 'close' (end of a group). cont: the next line continues."""
        self.end_word()
        if len(self.cmd) == 1 and self.cmd[0].plain and self.cmd[0] == "{":
            self.cmd = Cmd()  # only opens a group
        if kind == "seq" and self.after_pipe and not self.cmd:
            return  # `a | (` or `a | {` and a newline: the pipeline goes on
        self.drop = self.drop_in = False
        self.cont = cont or kind == "pipe"
        if self.cmd:
            if len(self.cmd) == 1 and self.cmd[0].plain and self.cmd[0] == "}":
                if not self.pl and self.pls:  # `{ a; } | b`: reopen a's pipeline
                    self.pl = self.pls.pop()
            else:
                self.cmd.group = self.group
                self.pl.append(self.cmd)
            self.cmd, self.after_pipe = Cmd(), False
        elif kind == "close" and not self.pl and self.pls:  # `(a;) | b`
            self.pl = self.pls.pop()
        if kind == "pipe":
            self.after_pipe = True
        elif kind == "seq" or (kind == "paren" and not self.after_pipe):  # `a | (b)` stays one pipeline
            if self.pl:
                self.pls.append(self.pl)
            self.pl, self.after_pipe = [], False

    def finish(self):
        self.sep("seq")
        self.after_pipe = False  # `a | > file` has no command at the end
        self.sep("seq")

    # -- pieces
    def sub(self, i):
        """Parse a nested level that starts at s[i] and ends at its ')'."""
        lex = Lexer(self.s, self.found, self.depth + 1)
        lex.i = i
        level = lex.parse(in_sub=True)
        self.found.append(level)
        return level, lex.i

    def dollar(self, i):
        s = self.s
        if s.startswith("$((", i):  # arithmetic: opaque, unless it is $( (a) | b )
            depth, j, inner = 0, i + 1, None
            while j < len(s):
                depth += (s[j] == "(") - (s[j] == ")")
                if depth == 1 and s[j] == ")" and inner is None:
                    inner = j  # the second ( is closed here
                if depth == 0:
                    break
                j += 1
            if depth == 0 and inner == j - 1:
                self.add("0", False)
                return j + 1
        if s.startswith("$(", i):
            level, j = self.sub(i + 2)
            self.subs.append(level)
            self.add("\0", False)
            return j
        name = s[i + 1:i + 2]
        self.add(VARIABLE if name.isalnum() or (name and name in "_{@*#?!$-") else "$")
        return i + 1

    def backtick(self, i):
        s, j, out = self.s, i + 1, []
        while j < len(s) and s[j] != "`":
            if s[j] == "\\" and j + 1 < len(s) and s[j + 1] in "`\\$":
                j += 1
            out.append(s[j])
            j += 1
        if j >= len(s):
            raise ValueError("unterminated backtick")
        level = Lexer("".join(out), self.found, self.depth + 1).parse()
        self.found.append(level)
        self.subs.append(level)
        self.add("\0", False)
        return j + 1

    def dquote(self, i):
        s, j = self.s, i + 1
        self.add("", False)
        while True:
            if j >= len(s):
                raise ValueError("unterminated quote")
            ch = s[j]
            if ch == '"':
                return j + 1
            if ch == "\\" and j + 1 < len(s):
                nxt = s[j + 1]
                if nxt in '$`"\\':
                    self.buf.append(nxt)
                elif nxt != "\n":
                    self.buf.append(ch + nxt)
                j += 2
            elif ch == "$":
                j = self.dollar(j)
            elif ch == "`":
                j = self.backtick(j)
            else:
                self.buf.append(ch)
                j += 1

    def redirect(self, i, pending):
        """At '<' or '>'. Returns the next index."""
        s = self.s
        if s.startswith("(", i + 1):  # process substitution <( ) >( )
            level, j = self.sub(i + 2)
            self.subs.append(level)
            self.add("\0", False)
            return j
        if self.started and self.plain and not self.subs and "".join(self.buf).isdigit():
            self.reset_word()  # file descriptor directly attached: 2>&1
        else:
            self.end_word()
        if s.startswith("<<<", i):
            self.drop = self.drop_in = True
            return i + 3
        if s.startswith("<<", i):  # heredoc: remember the delimiter, skip the body later
            j = i + 2
            strip = s.startswith("-", j)
            j += strip
            while j < len(s) and s[j] in " \t":
                j += 1
            word, quote = [], None
            while j < len(s):
                ch = s[j]
                if quote:
                    if ch == quote:
                        quote = None
                    else:
                        word.append(ch)
                elif ch in "'\"":
                    quote = ch
                elif ch == "\\" and j + 1 < len(s):
                    j += 1
                    word.append(s[j])
                elif ch in " \t\n;&|()<>":
                    break
                else:
                    word.append(ch)
                j += 1
            if word:
                pending.append(("".join(word), strip))
            return j
        j = i + 1
        if s[i] == ">" and s[j:j + 1] in (">", "&", "|") or s[i] == "<" and s[j:j + 1] in ("&", ">"):
            j += 1
        self.drop, self.drop_in = True, s[i] == "<"
        return j

    # -- main loop
    def parse(self, in_sub=False):
        s, n = self.s, len(self.s)
        self.pls, self.pl, self.cmd = [], [], Cmd()
        self.after_pipe = self.drop = self.drop_in = self.cont = False
        self.reset_word()
        pending, paren, i = [], 0, self.i
        self.group, groups = (), 0
        while i < n:
            c = s[i]
            if c in " \t":
                self.end_word()
                i += 1
            elif c == "\n":
                if not (self.cont and not self.started and not self.cmd):
                    self.sep("seq")  # a newline after | && || continues the command
                i = skip_heredocs(s, i + 1, pending)
                pending = []
            elif c == "\\":
                if i + 1 < n and s[i + 1] != "\n":
                    self.add(s[i + 1], False)
                i += 2
            elif c == "'":
                j = s.find("'", i + 1)
                if j < 0:
                    raise ValueError("unterminated quote")
                self.add(s[i + 1:j], False)
                i = j + 1
            elif c == '"':
                i = self.dquote(i)
            elif c == "`":
                i = self.backtick(i)
            elif c == "$":
                i = self.dollar(i)
            elif c == "#" and not self.started:
                while i < n and s[i] != "\n":
                    i += 1
            elif c in "<>":
                i = self.redirect(i, pending)
            elif c == "&" and s.startswith("&>", i):
                self.end_word()
                i += 3 if s.startswith("&>>", i) else 2
                self.drop = True
            elif c == "&" or c == ";":
                self.sep("seq", cont=s.startswith("&&", i))
                i += 2 if s.startswith("&&", i) else 1
            elif c == "|":
                nxt = s[i + 1:i + 2]
                self.sep("seq" if nxt == "|" else "pipe", cont=nxt == "|")  # || is not a pipe
                i += 2 if nxt in ("&", "|") else 1
            elif c == "(":
                paren += 1
                self.sep("paren")
                groups += 1
                self.group += (groups,)
                i += 1
            elif c == ")":
                i += 1
                if in_sub and paren == 0:
                    self.finish()
                    self.i = i
                    return self.pls
                paren = max(paren - 1, 0)
                self.sep("close")  # keeps the pipeline: `(a) | b`
                self.group = self.group[:-1]
            else:
                self.add(c)
                i += 1
        if in_sub:
            raise ValueError("unterminated command substitution")
        self.finish()
        return self.pls


def is_assignment(tok):
    name, eq, _ = tok.partition("=")
    return bool(eq and name and (name[0].isalpha() or name[0] == "_")
                and name.replace("_", "").isalnum())


def takes_next(option, valopts):
    """Is the value of this option (or of the last letter in -xyz) the next word?"""
    if option in valopts:
        return True
    if option.startswith("--"):
        return False
    for k, ch in enumerate(option[1:], 2):
        if "-" + ch in valopts:
            return k == len(option)  # otherwise the rest of the word is the value
    return False


def unwrap(cmd):
    """Strip shell keywords, VAR=value prefixes and wrapper programs."""
    i = 0
    while i < len(cmd):
        word = cmd[i]
        if (word.plain and word in KEYWORDS) or is_assignment(word):
            i += 1
            continue
        spec = WRAPPERS.get(os.path.basename(word))
        if spec is None:
            break
        valopts, npos = spec
        i += 1
        while i < len(cmd) and cmd[i].startswith("-") and cmd[i] != "-":
            if cmd[i] == "--":
                i += 1
                break
            i += 2 if takes_next(cmd[i], valopts) else 1
        i += npos
    out = Cmd(cmd[i:])
    out.stdin = cmd.stdin
    return out


def interpreter_kind(prog):
    if prog in SHELLS:
        return "shell"
    if prog == "python" or (prog.startswith("python") and prog[6:].replace(".", "").isdigit()):
        return "python"
    return prog if prog in ("node", "perl", "ruby") else None


def shell_source(args):
    """program_source for shells: all options come first, each o or O in a
    bundle takes one more word, then follows the program (-c) or the script."""
    i, inline, stdin = 0, False, False
    while i < len(args) and args[i][:1] in ("-", "+"):
        a = args[i]
        i += 1
        if a in ("-", "--"):
            break
        if a.startswith("--"):
            i += a in ("--rcfile", "--init-file")
            continue
        inline = inline or (a[0] == "-" and "c" in a)
        stdin = stdin or (a[0] == "-" and "s" in a)
        i += a.count("o") + a.count("O")
    word = args[i] if i < len(args) else None
    if inline:
        return "inline", word
    return ("stdin", None) if stdin or word is None else ("file", word)


def program_source(prog, args):
    """How an interpreter gets its program, see read_program. A script named
    /dev/stdin is the same as no script."""
    state, word = read_program(prog, args)
    return ("stdin", None) if state == "file" and word in STDIN_PATHS else (state, word)


def read_program(prog, args):
    """How an interpreter gets its program: ("stdin", None), ("inline", Word or
    None), ("file", Word), or ("none", None) if prog is no known interpreter."""
    kind = interpreter_kind(prog)
    if kind is None:
        return "none", None
    if kind == "shell":
        return shell_source(args)
    inline, inline_long, valopts = INTERPRETERS[kind]
    i = 0
    while i < len(args):
        a = args[i]
        nxt = args[i + 1] if i + 1 < len(args) else None
        if a == "--":
            return ("file", nxt) if nxt is not None else ("stdin", None)
        if a == "-":
            return "stdin", None
        if a.startswith("--"):
            if a.split("=")[0] in inline_long:
                return "inline", None if "=" in a else nxt
            i += 2 if a in valopts else 1
            continue
        if a[:1] == "-":
            for ch in a[1:]:
                if ch in inline:
                    return "inline", nxt
                if "-" + ch in valopts:
                    break
            i += 2 if takes_next(a, valopts) else 1
            continue
        return "file", a  # first positional is a script file
    return "stdin", None


def has_download(level):
    """Does this parsed level run curl/wget (directly or in a nested level)?"""
    for pl in level:
        for cmd in pl:
            cmd = unwrap(cmd)
            if cmd and os.path.basename(cmd[0]) in ("curl", "wget"):
                return True
            if any(has_download(sub) for word in cmd for sub in word.subs):
                return True
    return False


def starts_with_download(word):
    """Is the word's text (a program string) a download substitution at its
    start? `$(curl x)` and `<(curl x)` yes, `echo $(curl x)` no."""
    return bool(word.subs) and word.lstrip().startswith("\0") and has_download(word.subs[0])


# ------------------------------------------------------------------ git checks

def is_no_verify(tok):
    # git accepts unambiguous abbreviations of long options
    return tok.startswith("--no-veri") and "--no-verify".startswith(tok)


def git(cwd, *args):
    """Output of a read-only git command, "" if it fails."""
    while not os.path.isdir(cwd) and os.path.dirname(cwd) != cwd:
        cwd = os.path.dirname(cwd)  # `mkdir x && cd x && git ...`: x does not exist yet
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", LC_ALL="C")
    try:
        done = subprocess.run(["git", "-C", cwd, "-c", "core.fsmonitor=false"] + list(args), env=env,
                              stdin=subprocess.DEVNULL, capture_output=True, timeout=3)
    except (OSError, ValueError, subprocess.SubprocessError):
        return ""
    return os.fsdecode(done.stdout) if done.returncode == 0 else ""


def would_lose(cwd, paths=(), target=None, index=True, recurse=False):
    """Would overwriting tracked files under these paths lose content?
    index=False: the files come from the index, so staged content survives.
    target: commit the files come from, None for the index or HEAD."""
    top = git(cwd, "rev-parse", "--show-toplevel").rstrip("\n")
    if not top:
        return False
    # git leaves the files of submodules alone, unless it is told to recurse
    recurse = recurse or git(cwd, "config", "--type=bool", "--get", "submodule.recurse").strip() == "true"
    status = git(cwd, "status", "--porcelain", "-z", "--untracked-files=no",
                 "--ignore-submodules=" + ("none" if recurse else "all"), "--", *paths).split("\0")
    while status:
        line = status.pop(0)
        x, y, name = line[:1], line[1:2], line[3:]
        if x in "RC" and x:
            status.pop(0)  # the old name
        if y and y not in " D":
            return True  # content on disk that is not in the index
        if index and (x and x in "MTARCU" or x == "D" and os.path.lexists(os.path.join(top, name))):
            return True
    if target and not hidden(target):  # untracked files that the target would overwrite
        new = git(cwd, "diff", "--cached", "--name-only", "--no-renames", "--no-relative", "--diff-filter=D", "-z", target, "--", *paths)
        hits = [n for n in new.split("\0") if n and in_the_way(top, n)]
        if hits and git(cwd, "config", "--type=bool", "--get", "core.ignorecase").strip() == "true":
            tracked = {n.lower() for n in git(top, "ls-files", "-z").split("\0")}
            hits = [n for n in hits if n.lower() not in tracked]  # a.txt renamed to A.txt
        return bool(hits)
    return False


def in_the_way(top, name):
    """Is there a file at this path, or a file where it needs a folder?"""
    if os.path.lexists(os.path.join(top, name)):
        return True
    parts = name.split("/")
    return any(os.path.isfile(os.path.join(top, *parts[:n])) for n in range(1, len(parts)))


def hidden(word):
    """Does the word contain a variable or a command substitution?"""
    return "\0" in word or VARIABLE in word


LONG_OPTIONS = ("--hard", "--force", "--force-create", "--discard-changes", "--source", "--staged", "--worktree",
                "--dry-run", "--exclude", "--interactive", "--patch", "--merge", "--ours", "--theirs",
                "--orphan", "--conflict", "--detach", "--create", "--recurse-submodules")


def read_options(rest, short_values="", long_values=()):
    """Returns (options as (name, value) pairs, words before --, words after --
    or None). Short options are split: -fd gives ("f", None), ("d", None)."""
    opts, words, i = [], [], 0
    while i < len(rest):
        a = rest[i]
        i += 1
        if a == "--":
            return opts, words, list(rest[i:])
        if a.startswith("--"):
            name, eq, value = a.partition("=")
            if name not in LONG_OPTIONS and len(name) > 4:  # git accepts --forc for --force
                name = next((full for full in LONG_OPTIONS if full.startswith(name)), name)
            if not eq and name in long_values:
                value, i = "".join(rest[i:i + 1]), i + 1
            opts.append((name, value))
        elif a.startswith("-") and a != "-":
            for k, ch in enumerate(a[1:], 2):
                if ch in short_values:
                    if k < len(a):
                        opts.append((ch, a[k:]))
                    else:
                        opts.append((ch, "".join(rest[i:i + 1])))
                        i += 1
                    break
                opts.append((ch, None))
        else:
            words.append(a)
    return opts, words, None


def discards_work(sub, rest, cwd):
    """Would this git command destroy work that exists nowhere else?"""
    if sub == "stash":
        return rest[:1] == ["clear"] and bool(git(cwd, "stash", "list"))
    values = {"switch": ("cC", ("--create", "--force-create", "--orphan")), "restore": ("s", ("--source",)),
              "checkout": ("bB", ("--orphan", "--conflict")), "clean": ("e", ("--exclude",))}
    opts, words, after = read_options(rest, *values.get(sub, ("", ())))
    if sub in ("checkout", "switch"):
        words = ["@{-1}" if w == "-" else w for w in words]  # the previous branch
    names = {name for name, _ in opts}
    recurse = "--recurse-submodules" in names
    if sub == "reset":
        return "--hard" in names and would_lose(cwd, target=words[0] if words else None, recurse=recurse)
    if sub == "switch":
        return (bool(names & {"f", "--force", "--discard-changes"})
                and would_lose(cwd, target=words[0] if words else None, recurse=recurse))
    if sub == "clean":
        force = sum(name in ("f", "--force") for name, _ in opts)
        if not force or names & {"n", "--dry-run", "i", "--interactive"}:
            return False
        flags = ["-f"] * force + ["-" + ch for ch in "dxX" if ch in names]
        flags += ["--exclude=" + value for name, value in opts if name in ("e", "--exclude") and value]
        paths = words + (after or [])
        known = [p for p in paths if not hidden(p)]
        if paths and not known:
            return False
        return any(line.startswith("Would remove")
                   for line in git(cwd, "clean", "-n", *flags, "--", *known).splitlines())
    if sub not in ("checkout", "restore") or names & {"p", "m", "--patch", "--ours", "--theirs", "--merge"}:
        return False
    if sub == "restore":
        staged = bool(names & {"S", "--staged"})
        if staged and not names & {"W", "--worktree"}:
            return False  # only takes files out of the index
        target = next((value for name, value in opts if name in ("s", "--source")), None)
        paths, index, force = words + (after or []), staged, False
    else:
        force = bool(names & {"f", "--force"})
        is_commit = bool(words) and (after is not None or hidden(words[0]) or bool(
            git(cwd, "rev-parse", "--verify", "--quiet", "--end-of-options", words[0] + "^{object}")))
        target = words[0] if is_commit else None
        paths = after if after is not None else words[1:] if is_commit else words
        if names & {"b", "B", "--orphan", "--detach"}:
            paths = []
        elif force and after is None and len(words) == 1 and not is_commit \
                and not os.path.lexists(os.path.join(cwd, words[0])):
            paths = []  # `checkout -f topic` where only origin/topic exists
        index = is_commit
    if paths:
        known = [p for p in paths if not hidden(p)]
        return bool(known) and would_lose(cwd, known, target, index, recurse)
    return force and would_lose(cwd, target=target, recurse=recurse)


def enter(cwd, target):
    """Folder after `cd target`, None if it is not known."""
    if cwd and target == "\0" and target.subs and target.subs[0] == [[["git", "rev-parse", "--show-toplevel"]]]:
        return git(cwd, "rev-parse", "--show-toplevel").rstrip("\n") or None
    target = os.path.expanduser(target)
    if hidden(target) or target == "-" or (cwd is None and not os.path.isabs(target)):
        return None
    path = os.path.normpath(os.path.join(cwd or "/", target))
    if os.path.isabs(target) and not os.path.isdir(path):
        return cwd  # the cd fails
    return path


def check_git(args, cwd=None):
    """args: words after the git program, cwd: folder it runs in, None if
    unknown. Returns a set of rule ids."""
    hits = set()
    i = 0
    while i < len(args) and args[i].startswith("-"):
        a = args[i]
        conf = None
        if a in ("-c", "--config-env") and i + 1 < len(args):
            conf, i = args[i + 1], i + 2
        elif a.startswith("--config-env="):
            conf, i = a.split("=", 1)[1], i + 1
        elif a == "-C" and i + 1 < len(args):
            cwd, i = enter(cwd, args[i + 1]), i + 2
        elif a in ("--git-dir", "--work-tree", "--namespace"):
            cwd, i = None, i + 2
        else:
            if a.startswith(("--git-dir=", "--work-tree=")):
                cwd = None
            i += 1
        if conf is not None and conf.split("=", 1)[0].lower() == "core.hookspath":
            hits.add("no-verify")
    if i >= len(args):
        return hits
    sub, rest = args[i], args[i + 1:]

    if sub == "config":
        hits |= check_git_config(rest)
    if cwd is not None and discards_work(sub, rest, cwd):
        hits.add("discard-work")

    short_val = VALUE_SHORT.get(sub, "")
    done, j = False, 0
    while j < len(rest):
        a = rest[j]
        j += 1
        if done or not a.startswith("-") or a == "-":
            if sub == "push" and a.startswith("+"):
                hits.add("force-push")
        elif a == "--":
            done = True
        elif a.startswith("--"):
            if is_no_verify(a) and sub in NO_VERIFY_SUBS:
                hits.add("no-verify")
            elif sub == "push" and (a == "--force" or a.startswith("--m") and "--mirror".startswith(a)):
                hits.add("force-push")
            elif a in VALUE_LONG or (a == "--squash" and sub == "commit"):
                j += 1
        else:
            letters = a[1:]
            for k, ch in enumerate(letters):
                if sub in ("commit", "am") and ch == "n":
                    hits.add("no-verify")
                if sub == "push" and ch == "f":
                    hits.add("force-push")
                if ch in short_val:  # the rest of the cluster (or next word) is its value
                    j += k == len(letters) - 1
                    break
                if sub in ("commit", "am") and ch in "uS":  # optional value, attached
                    break
    return hits


def check_git_config(rest):
    """`git config core.hooksPath <value>` writes. A relative path such as
    .husky is normal project setup; empty or absolute paths disable hooks."""
    if any(a in READ_FLAGS for a in rest):
        return set()
    pos, i = [], 0
    while i < len(rest):
        a = rest[i]
        if a == "--":
            pos += rest[i + 1:]
            break
        if a.startswith("-") and a != "-":
            i += 2 if a in CONFIG_VALUE_OPTS else 1
            continue
        pos.append(a)
        i += 1
    if pos and pos[0] in ("get", "unset", "list", "edit"):
        return set()
    if pos and pos[0] == "set":  # git >= 2.46
        pos = pos[1:]
    if len(pos) >= 2 and pos[0].lower() == "core.hookspath":
        value = pos[1]
        if value.strip() == "" or value[0] in "/~":  # values with $VAR or $(...) are not judged
            return {"no-verify"}
    return set()


# ----------------------------------------------------------------- orchestrate

def check_level(level, depth, start, seen):
    """start: folder at the beginning. seen: ids of levels already checked."""
    if id(level) in seen:
        return set()
    seen.add(id(level))
    hits, folders = set(), {(): start}  # a cd inside ( ) does not leave it
    for pl in level:
        for group in (c.group[:n] for c in pl for n in range(1, len(c.group) + 1)):
            folders.setdefault(group, folders[group[:-1]])
        for sub in (sub for c in pl for word in (*c, *c.stdin) for sub in word.subs):
            hits |= check_level(sub, depth, folders[pl[0].group], seen)
        cmds = [unwrap(c) for c in pl]
        progs = [os.path.basename(c[0]) if c else "" for c in cmds]
        for i, (cmd, prog) in enumerate(zip(cmds, progs)):
            args, cwd = cmd[1:], folders[pl[i].group]
            if prog == "git":
                hits |= check_git(args, cwd)
            elif prog == "cd":
                dirs = [a for a in args if a == "-" or not a.startswith("-")]
                if len(cmds) == 1:  # in a pipeline it runs in a process of its own
                    folders[pl[i].group] = enter(cwd, dirs[0] if dirs else Word("~", True, []))
            elif prog in ("eval", "source", "."):
                if args and starts_with_download(args[0]):
                    hits.add("pipe-to-shell")
            else:
                state, word = program_source(prog, args)
                if word is not None and starts_with_download(word):
                    hits.add("pipe-to-shell")
                if state == "stdin" and any(starts_with_download(w) for w in cmd.stdin):
                    hits.add("pipe-to-shell")  # bash < <(curl ...), bash <<< "$(curl ...)"
                if state == "inline" and word is not None and prog in SHELLS:
                    hits |= check_command(str(word), depth + 1, cwd)
            if prog in ("curl", "wget"):
                for j in range(i + 1, len(cmds)):
                    if program_source(progs[j], cmds[j][1:])[0] == "stdin":
                        hits.add("pipe-to-shell")
    return hits


def check_command(command, depth=0, cwd=None):
    """Returns the set of rule ids violated by a Bash command line that starts
    in the folder cwd (None: unknown)."""
    if depth > 3:
        return set()
    found = []
    try:
        found.append(Lexer(command, found).parse())
    except (ValueError, RecursionError):
        return set()  # cannot read it: do not block
    hits, seen = set(), set()
    for level in [found[-1]] + found[:-1]:  # the whole line first: it knows the folders
        hits |= check_level(level, depth, cwd, seen)
    return hits


def check_linter(data, tool_input):
    path = tool_input.get("file_path")
    if not isinstance(path, str) or not path:
        return set()
    cwd = data.get("cwd")
    path = os.path.expanduser(path)
    if isinstance(cwd, str) and cwd:
        path = os.path.join(cwd, path)
    name = os.path.basename(path).lower()
    is_cfg = (name in LINTER_NAMES or name.startswith(".markdownlint")
              or any(name == s or name.startswith(s + ".") for s in LINTER_STEMS))
    # lexists: a dangling symlink still counts as existing
    return {"linter-config"} if is_cfg and os.path.lexists(path) else set()


def decide(data):
    """Returns the first violated, enabled rule id, or None."""
    off = {r.strip().lower() for r in os.environ.get("KIT_GUARD_OFF", "").split(",")}
    if "all" in off or not isinstance(data, dict):
        return None
    tool, tool_input = data.get("tool_name"), data.get("tool_input")
    if not isinstance(tool, str) or not isinstance(tool_input, dict):
        return None
    hits = set()
    if tool == "Bash" and isinstance(tool_input.get("command"), str):
        cwd = data.get("cwd")
        cwd = cwd if isinstance(cwd, str) and os.path.isabs(cwd) else None
        hits = check_command(tool_input["command"], cwd=cwd)
    elif tool in EDIT_TOOLS:
        hits = check_linter(data, tool_input)
    for rule in MESSAGES:  # fixed order for stable output
        if rule in hits and rule not in off:
            return rule
    return None


def main():
    try:
        rule = decide(json.loads(sys.stdin.read()))
    except Exception:  # never break the session because of the guard itself
        return 0
    if rule:
        sys.stderr.write("kit-guard [%s]: %s\n" % (rule, MESSAGES[rule]))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
