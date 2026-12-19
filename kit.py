#!/usr/bin/env python3
"""Pack installer for the starter kit.

Installs reviewed third-party skills from a catalogue that pins every skill to an
exact commit and a content hash. Nothing is installed unless the hash matches.
Python 3.9+, standard library only.
"""
import argparse
import difflib
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unicodedata
import urllib.error
import urllib.request
import urllib.parse
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
MAX_BYTES = 400 * 1024 * 1024
TIMEOUT = 30
BULK_HINT = 60
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
STATE_FILE = "KIT-SOURCE.json"
LICENSE_FILE = "LICENSE.upstream"
GENERATED = (STATE_FILE, LICENSE_FILE)  # ignored in the top level when hashing


class KitError(Exception):
    pass


# ---------------------------------------------------------------- output

def clean(text):
    return "".join(c for c in str(text) if unicodedata.category(c) != "Cc")


def say(msg="", err=False):
    for line in str(msg).split("\n"):
        print(clean(line), file=sys.stderr if err else sys.stdout)


# ---------------------------------------------------------------- hashing

def is_junk(name):
    return name in ("__pycache__", ".DS_Store") or name.endswith(".pyc")


def _walk(directory, lenient=False):
    """Yield (relative posix path, absolute path, is_regular) for all entries.

    lenient=True skips generated junk (__pycache__, *.pyc, .DS_Store), for local folders only.
    """
    for dirpath, dirnames, filenames in os.walk(directory):
        if lenient:
            dirnames[:] = [d for d in dirnames if not is_junk(d)]
        dirnames.sort()
        for name in sorted(filenames + [d for d in dirnames if os.path.islink(os.path.join(dirpath, d))]):
            if lenient and is_junk(name):
                continue
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, directory).replace(os.sep, "/")
            yield rel, full, os.path.isfile(full) and not os.path.islink(full)


def tree_hash(directory, lenient=False):
    """sha256 over sorted 'path NUL sha256(file) newline' for regular files."""
    entries = []
    for rel, full, regular in _walk(directory, lenient):
        if not regular or rel in GENERATED:
            continue
        with open(full, "rb") as fh:
            entries.append((rel, _digest(fh)))
    outer = hashlib.sha256()
    for rel, digest in sorted(entries):
        outer.update(rel.encode("utf-8") + b"\0" + digest.encode() + b"\n")
    return outer.hexdigest()


def _digest(fh):
    h = hashlib.sha256()
    for chunk in iter(lambda: fh.read(1 << 20), b""):
        h.update(chunk)
    return h.hexdigest()


def count_files(directory, lenient=False):
    return sum(1 for rel, _, regular in _walk(directory, lenient) if regular and rel not in GENERATED)


def has_irregular(directory, lenient=False):
    return any(not regular for _, _, regular in _walk(directory, lenient))


# ---------------------------------------------------------------- catalogue

def catalog_path():
    return os.environ.get("KIT_CATALOG") or os.path.join(ROOT, "catalog", "catalog.json")


def load_catalog():
    path = catalog_path()
    try:
        with open(path, encoding="utf-8") as fh:
            cat = json.load(fh)
        if not all(k in cat for k in ("sources", "packs", "skills")):
            raise ValueError("missing sources, packs or skills")
    except (OSError, ValueError, RecursionError, TypeError) as exc:
        raise KitError("cannot read catalogue %s: %s" % (path, exc))
    cat["by_name"] = {s.get("name"): s for s in cat["skills"]}
    return cat


def skill_license(cat, skill):
    src = cat["sources"].get(skill["source"], {})
    return (skill.get("license") or src.get("license", "unknown"),
            skill.get("license_path") or src.get("license_path", ""))


def resolve(cat, targets):
    """Expand packs, skills and 'all' into a list of skills. Raises KitError (usage)."""
    packs, names = cat["packs"], cat["by_name"]
    out, seen = [], set()
    for t in targets:
        if t == "all":
            found = cat["skills"]
        elif t in packs and t in names:
            raise UsageError("'%s' is both a pack and a skill name" % t)
        elif t in packs:
            found = [s for s in cat["skills"] if s["pack"] == t]
        elif t in names:
            found = [names[t]]
        else:
            close = difflib.get_close_matches(t, list(packs) + list(names) + ["all"], n=5, cutoff=0.5)
            hint = " Did you mean: %s?" % ", ".join(close) if close else ""
            raise UsageError("unknown name '%s'.%s" % (t, hint))
        for s in found:
            if s["name"] not in seen:
                seen.add(s["name"])
                out.append(s)
    return out


class UsageError(KitError):
    pass


# ---------------------------------------------------------------- installed state

def skills_dir(claude):
    return os.path.join(claude, "skills")


def read_state(path):
    """Return the KIT-SOURCE.json dict of an installed skill folder, or None."""
    try:
        with open(os.path.join(path, STATE_FILE), encoding="utf-8") as fh:
            rec = json.load(fh)
        if isinstance(rec, dict) and rec.get("name") == os.path.basename(path) and SHA_RE.match(str(rec.get("sha256", ""))):
            return rec
    except (OSError, ValueError, RecursionError):
        pass
    return None


def inspect_target(claude, name):
    """Return (kind, record, changed). kind: absent | symlink | foreign | ours."""
    path = os.path.join(skills_dir(claude), name)
    if os.path.islink(path):
        return "symlink", None, False
    if not os.path.lexists(path):
        return "absent", None, False
    rec = read_state(path) if os.path.isdir(path) else None
    if rec is None:
        return "foreign", None, False
    try:
        changed = (tree_hash(path, True) != rec["sha256"] or has_irregular(path, True)
                   or not os.path.isfile(os.path.join(path, "SKILL.md")))
    except OSError:
        changed = True  # cannot be read, so it cannot be shown to be unchanged
    return "ours", rec, changed


def installed_names(claude):
    base = skills_dir(claude)
    if not os.path.isdir(base):
        return []
    return sorted(n for n in os.listdir(base)
                  if not n.startswith(".") and not os.path.islink(os.path.join(base, n))
                  and os.path.isdir(os.path.join(base, n)) and read_state(os.path.join(base, n)))


# ---------------------------------------------------------------- download

class _HttpsOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://"):
            raise urllib.error.URLError("refusing redirect to non-https URL")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def archive_url(src):
    override = os.environ.get("KIT_ARCHIVE_BASE")
    if override:
        try:
            parts = urllib.parse.urlsplit(override)
            host, userinfo = parts.hostname, "@" in parts.netloc
            parts.port
        except ValueError:
            raise KitError("KIT_ARCHIVE_BASE must be file:// or http://127.0.0.1")
        if not (parts.scheme == "file" or (parts.scheme == "http" and host == "127.0.0.1" and not userinfo)):
            raise KitError("KIT_ARCHIVE_BASE must be file:// or http://127.0.0.1")
        base = override.rstrip("/")
    else:
        base = "https://codeload.github.com"
    return "%s/%s/tar.gz/%s" % (base, src["repo"], src["commit"])


def archive_ok(path):
    try:
        with tarfile.open(path, "r:gz") as tar:
            for _ in tar:
                pass
        return True
    except Exception:
        return False


class Fetcher:
    """Downloads one archive per source and run, with an on-disk cache."""

    def __init__(self, claude, cat):
        self.cache = os.path.join(claude, "cache", "starter-kit")
        self.cat = cat
        self.memo = {}

    def get(self, key):
        if key not in self.memo:
            try:
                self.memo[key] = self._get(key)
            except Exception as exc:
                self.memo[key] = exc if isinstance(exc, KitError) else KitError("download failed: %s" % exc)
        if isinstance(self.memo[key], Exception):
            raise self.memo[key]
        return self.memo[key]

    def _get(self, key):
        src = self.cat["sources"].get(key)
        if not src or not REPO_RE.match(str(src.get("repo", ""))) or not COMMIT_RE.match(str(src.get("commit", ""))):
            raise KitError("source '%s' is missing or malformed" % key)
        os.makedirs(self.cache, exist_ok=True)
        final = os.path.join(self.cache, "%s-%s.tar.gz" % (src["repo"].replace("/", "__"), src["commit"]))
        if os.path.isfile(final) and archive_ok(final):
            return final
        fd, tmp = tempfile.mkstemp(dir=self.cache, suffix=".part")
        try:
            with os.fdopen(fd, "wb") as out:
                self._download(archive_url(src), out)
            if not archive_ok(tmp):
                raise KitError("downloaded archive of %s is not a valid tar.gz" % src["repo"])
            os.replace(tmp, final)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
        return final

    @staticmethod
    def _download(url, out):
        opener = urllib.request.build_opener(_HttpsOnly)
        total = 0
        with opener.open(url, timeout=TIMEOUT) as resp:
            while True:
                chunk = resp.read(1 << 20)
                if not chunk:
                    return
                total += len(chunk)
                if total > MAX_BYTES:
                    raise KitError("archive larger than %d MB, aborted" % (MAX_BYTES >> 20))
                out.write(chunk)


# ---------------------------------------------------------------- safe extraction

def extract(archive, path, dest, license_path=""):
    """Copy regular files below `path` of the archive into `dest` (never extractall).

    Returns the bytes of `license_path` (or None). Raises KitError on anything unsafe.
    """
    want = path.strip("/").split("/")
    lic = license_path.strip("/").split("/") if license_path else None
    license_bytes, found, total = None, 0, 0
    with tarfile.open(archive, "r:gz") as tar:
        for m in tar:
            parts = m.name.split("/")
            rest = parts[1:]  # drop the top-level folder name-commit/
            in_skill = rest[:len(want)] == want
            is_license = lic is not None and rest == lic
            if not (in_skill or is_license):
                continue
            if m.name.startswith("/") or ".." in parts or "" in rest[:-1] or "\\" in m.name or "\0" in m.name:
                raise KitError("unsafe path in archive: %r" % m.name)
            if in_skill and len(rest) == len(want) + 1 and rest[-1] in GENERATED:
                raise KitError("archive uses the reserved file name %s" % rest[-1])
            if m.isdir():
                continue
            if not m.isreg():
                if in_skill:
                    raise KitError("archive contains a link or special file: %r" % m.name)
                continue
            total += m.size
            if total > MAX_BYTES:
                raise KitError("skill larger than %d MB" % (MAX_BYTES >> 20))
            src = tar.extractfile(m)
            if is_license and m.size < (1 << 20):
                license_bytes = src.read()
                src = None
            if in_skill:
                if src is None:
                    src = tar.extractfile(m)
                target = os.path.join(dest, *rest[len(want):])
                if len(rest) == len(want):
                    raise KitError("skill path is a file, not a folder: %s" % path)
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with open(target, "wb") as out:
                    shutil.copyfileobj(src, out)
                os.chmod(target, 0o755 if m.mode & 0o111 else 0o644)
                found += 1
    if not found:
        raise KitError("path '%s' not found in archive" % path)
    return license_bytes


def copy_bundled(skill, dest):
    src = os.path.join(ROOT, skill["path"])
    if not os.path.isdir(src) or has_irregular(src, True):
        raise KitError("bundled skill folder missing or contains links: %s" % skill["path"])
    for rel, full, _ in _walk(src, True):
        if rel in GENERATED:
            raise KitError("bundled skill uses the reserved file name %s" % rel)
        target = os.path.join(dest, *rel.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copyfile(full, target)
        os.chmod(target, 0o755 if os.access(full, os.X_OK) else 0o644)


def stage_skill(cat, fetcher, skill, stage):
    """Build a verified skill folder inside `stage`. Returns its path."""
    folder = os.path.join(stage, skill["name"])
    os.makedirs(folder)
    if skill["source"] == "kit":
        copy_bundled(skill, folder)
        lic = None
    else:
        lic_path = skill_license(cat, skill)[1]
        lic = extract(fetcher.get(skill["source"]), skill["path"], folder, lic_path)
        if lic is None:
            raise KitError("license file '%s' not found in source" % lic_path)
    got = tree_hash(folder)
    if got != skill["sha256"]:
        raise KitError("hash mismatch (expected %s..., got %s...)" % (skill["sha256"][:12], got[:12]))
    if lic is not None and not any(n.lower().startswith("license") for n in os.listdir(folder)):
        with open(os.path.join(folder, LICENSE_FILE), "wb") as fh:
            fh.write(lic)
    return folder


def write_state(cat, skill, folder):
    src = cat["sources"].get(skill["source"], {})
    rec = {"name": skill["name"], "pack": skill["pack"],
           "repo": src.get("repo", "kit"), "commit": src.get("commit", ""),
           "path": skill["path"], "license": skill_license(cat, skill)[0],
           "sha256": skill["sha256"], "installed_at": now()}
    with open(os.path.join(folder, STATE_FILE), "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=2)
        fh.write("\n")


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------- backup / swap

class Backups:
    def __init__(self, claude):
        base = os.path.join(claude, "backups", "kit-" + datetime.now().strftime("%Y%m%d-%H%M%S"))
        self.root, n = base, 1
        while os.path.exists(self.root):
            n += 1
            self.root = "%s-%d" % (base, n)

    def slot(self, name):
        os.makedirs(self.root, exist_ok=True)
        return os.path.join(self.root, name)


def swap_in(staged, target, trash, backup_to=None):
    """Atomically put `staged` at `target`; move any old copy to backup_to or delete it."""
    old = None
    if os.path.lexists(target):
        old = backup_to or os.path.join(trash, "old-" + os.path.basename(target))
        os.replace(target, old)
    try:
        os.replace(staged, target)
    except BaseException:
        if old:
            os.replace(old, target)
        raise
    if old and not backup_to:
        shutil.rmtree(old, ignore_errors=True)


def run_jobs(claude, cat, jobs):
    """jobs: list of (skill, backup_old). Returns (done, failures)."""
    done, failures = [], []
    if not jobs:
        return done, failures
    base = skills_dir(claude)
    os.makedirs(base, exist_ok=True)
    fetcher, backups = Fetcher(claude, cat), Backups(claude)
    stage = tempfile.mkdtemp(dir=base, prefix=".kit-stage-")
    try:
        for skill, backup_old in jobs:
            name = skill["name"]
            try:
                folder = stage_skill(cat, fetcher, skill, os.path.join(stage, "new-" + name))
                write_state(cat, skill, folder)
                target = os.path.join(base, name)
                # Look again: the folder may have changed while the prompt or download was open.
                kind, _, changed = inspect_target(claude, name)
                if kind == "symlink":
                    raise KitError("target is a symlink, left untouched")
                needs_backup = kind == "foreign" or (kind == "ours" and changed)
                if needs_backup and not backup_old:
                    what = "exists and was not installed by this tool" if kind == "foreign" else "was changed by you"
                    raise KitError("%s, kept (appeared or changed since the plan; use --replace/--force)" % what)
                swap_in(folder, target, stage, backups.slot(name) if needs_backup else None)
                done.append(name)
                say("installed %s" % name)
            except Exception as exc:
                failures.append("%s: %s" % (name, exc))
                say("FAILED %s: %s" % (name, exc), err=True)
    finally:
        if any(n.startswith("old-") for n in os.listdir(stage)):
            say("Kept %s: it still holds a previous copy. Inspect it and delete it yourself." % stage, err=True)
        else:
            shutil.rmtree(stage, ignore_errors=True)
    if os.path.isdir(backups.root):
        say("Backups of replaced copies: %s" % backups.root)
    return done, failures


# ---------------------------------------------------------------- commands

def confirm(args, question="Proceed?"):
    if args.yes:
        return True
    try:
        answer = input("%s [y/N] " % question)
    except (EOFError, RuntimeError, ValueError, OSError):  # no usable stdin: decline
        answer = ""
    return answer.strip().lower() in ("y", "yes", "j", "ja")


def finish(done_label, done, skipped, failures):
    say("Done: %d %s, %d skipped, %d failed." % (len(done), done_label, len(skipped), len(failures)))
    if failures:
        say("Problems:", err=True)
        for f in failures:
            say("  - " + f, err=True)
    return 1 if failures else 0


def report_stale(claude):
    base = skills_dir(claude)
    try:
        names = sorted(n for n in os.listdir(base) if n.startswith((".kit-stage-", ".kit-trash-")))
    except OSError:
        return
    for n in names:
        say("Leftover from an interrupted run: %s. It may hold an old copy of a skill. "
            "Look inside and delete it yourself; this tool never does." % os.path.join(base, n), err=True)


def show_plan(cat, skills, verb, claude="", replacing=()):
    chars = sum(s.get("description_chars", 0) for s in skills)
    say("Will %s %d skill(s), adding %d description characters:" % (verb, len(skills), chars))
    for s in skills:
        mark = " replaces your version, backup in %s" % os.path.join(claude, "backups") if s["name"] in replacing else ""
        say("  %s [%s] %d chars%s" % (s["name"], s["pack"], s.get("description_chars", 0), mark))
        if s.get("requires"):
            say("      requires: %s" % ", ".join(map(str, s["requires"])))
        if s.get("note"):
            say("      note: %s" % s["note"])
    if len(skills) > BULK_HINT:
        say("Note: the descriptions of all installed skills load in every session. "
            "%d skills add %d characters of context each time." % (len(skills), chars))


def cmd_list(args, cat):
    have = set(installed_names(args.claude_dir))
    if args.pack:
        if args.pack not in cat["packs"]:
            raise UsageError("unknown pack '%s'. Packs: %s" % (args.pack, ", ".join(cat["packs"])))
        for s in cat["skills"]:
            if s["pack"] == args.pack:
                say("%s %s: %s" % ("*" if s["name"] in have else " ", s["name"], s.get("summary", "")))
                if s.get("note"):
                    say("      note: %s" % s["note"])
        return 0
    for key, pack in cat["packs"].items():
        members = [s for s in cat["skills"] if s["pack"] == key]
        say("%-24s %3d skills %7d description chars %3d installed  %s" % (
            key, len(members), sum(s.get("description_chars", 0) for s in members),
            sum(1 for s in members if s["name"] in have), pack.get("title", "")))
    return 0


def cmd_search(args, cat):
    words = [w.lower() for w in args.words]
    hits = 0
    for s in cat["skills"]:
        text = " ".join([s["name"], s["pack"], s.get("summary", ""), s.get("note", "")]).lower()
        if all(w in text for w in words):
            say("%s [%s] %s" % (s["name"], s["pack"], s.get("summary", "")))
            hits += 1
    if not hits:
        say("No skill matches.")
    return 0


def describe_state(cat, claude, skill):
    kind, rec, changed = inspect_target(claude, skill["name"])
    if kind == "absent":
        return "not installed"
    if kind != "ours":
        return "name taken by a skill this tool did not install" if kind == "foreign" else "name is a symlink"
    if changed:
        return "installed, changed by you"
    return "installed, ok" if rec["sha256"] == skill["sha256"] else "installed, update available"


def cmd_info(args, cat):
    skill = cat["by_name"].get(args.skill)
    if not skill:
        raise UsageError("unknown skill '%s'.%s" % (args.skill, _close(args.skill, cat["by_name"])))
    lic, _ = skill_license(cat, skill)
    src = cat["sources"].get(skill["source"])
    say("%s (pack: %s)" % (skill["name"], skill["pack"]))
    say(skill.get("summary", ""))
    if src:
        say("Source: %s/tree/%s/%s" % (src.get("url", "https://github.com/" + src["repo"]), src["commit"], skill["path"]))
    else:
        say("Source: bundled in this repository at %s" % skill["path"])
    say("License: %s" % lic)
    say("Requires: %s" % (", ".join(map(str, skill.get("requires", []))) or "nothing"))
    if skill.get("note"):
        say("Note: %s" % skill["note"])
    say("Hash: %s" % skill["sha256"])
    say("State: %s" % describe_state(cat, args.claude_dir, skill))
    return 0


def _close(word, names):
    close = difflib.get_close_matches(word, list(names), n=5, cutoff=0.5)
    return " Did you mean: %s?" % ", ".join(close) if close else ""


def cmd_install(args, cat):
    skills = resolve(cat, args.targets)
    report_stale(args.claude_dir)
    jobs, skipped, current = [], [], []
    for s in skills:
        kind, rec, changed = inspect_target(args.claude_dir, s["name"])
        if kind == "absent":
            jobs.append((s, False))
        elif kind == "symlink":
            skipped.append("%s: target is a symlink, left untouched" % s["name"])
        elif kind == "foreign" or (kind == "ours" and changed):
            what = "exists and was not installed by this tool" if kind == "foreign" else "was changed by you"
            if args.replace:
                jobs.append((s, True))
            else:
                skipped.append("%s: %s, kept (use --replace to back it up and replace it)" % (s["name"], what))
        elif rec["sha256"] != s["sha256"]:
            jobs.append((s, False))
        else:
            current.append(s["name"])
    for line in skipped:
        say("skip " + line)
    if current:
        say("Already installed and unchanged: %s" % ", ".join(current))
    if not jobs:
        say("Nothing to install.")
        return finish("installed", [], current, skipped)
    show_plan(cat, [s for s, _ in jobs], "install", args.claude_dir, {s["name"] for s, b in jobs if b})
    if args.dry_run:
        say("Dry run: nothing was written.")
        return 0
    if not confirm(args):
        say("Cancelled. Nothing was written.")
        return 0
    done, failures = run_jobs(args.claude_dir, cat, jobs)
    return finish("installed", done, current, skipped + failures)


def cmd_update(args, cat):
    names = [s["name"] for s in resolve(cat, args.targets)] if args.targets else None
    report_stale(args.claude_dir)
    jobs, skipped = [], []
    for name in installed_names(args.claude_dir):
        skill = cat["by_name"].get(name)
        if skill is None or (names is not None and name not in names):
            continue
        kind, rec, changed = inspect_target(args.claude_dir, name)
        if kind != "ours" or rec["sha256"] == skill["sha256"]:
            continue
        if changed and not args.force:
            say("skip %s: changed by you, kept (use --force to back it up and update)" % name)
            skipped.append(name)
        else:
            jobs.append((skill, changed))
    if not jobs:
        say("Everything is up to date." if not skipped else "Nothing to update.")
        return 0
    show_plan(cat, [s for s, _ in jobs], "update", args.claude_dir, {s["name"] for s, b in jobs if b})
    if not confirm(args):
        say("Cancelled. Nothing was written.")
        return 0
    done, failures = run_jobs(args.claude_dir, cat, jobs)
    return finish("updated", done, skipped, failures)


def resolve_installed(cat, claude, targets):
    """Names for `remove`: catalogue names plus installed skills the catalogue no longer lists."""
    have, out = installed_names(claude), []
    for t in targets:
        if t == "all":
            found = list(have)
        elif t in cat["packs"] and t not in cat["by_name"]:
            found = [s["name"] for s in cat["skills"] if s["pack"] == t]
            found += [n for n in have if (read_state(os.path.join(skills_dir(claude), n)) or {}).get("pack") == t]
        elif t in cat["by_name"] or t in have:
            found = [t]
        else:
            raise UsageError("unknown name '%s'.%s" % (t, _close(t, list(cat["packs"]) + list(cat["by_name"]) + have + ["all"])))
        out += [n for n in dict.fromkeys(found) if n not in out]
    return out


def cmd_remove(args, cat):
    base = skills_dir(args.claude_dir)
    report_stale(args.claude_dir)
    plan, problems = [], []
    for name in resolve_installed(cat, args.claude_dir, args.targets):
        kind, rec, changed = inspect_target(args.claude_dir, name)
        if kind == "ours":
            plan.append((name, changed))
        elif kind in ("foreign", "symlink"):
            say("skip %s: not installed by this tool, left untouched" % name)
    if not plan:
        say("Nothing to remove.")
        return 0
    say("Will remove %d skill(s):" % len(plan))
    for name, changed in plan:
        say("  %s%s" % (name, "  (changed by you: moved to backups instead of deleted)" if changed else ""))
    if not confirm(args):
        say("Cancelled. Nothing was removed.")
        return 0
    backups, removed = Backups(args.claude_dir), []
    for name, _ in plan:
        target = os.path.join(base, name)
        try:
            kind, rec, changed = inspect_target(args.claude_dir, name)  # look again before touching it
            if kind != "ours":
                say("skip %s: no longer a skill installed by this tool, left untouched" % name)
                continue
            if changed:
                dest = backups.slot(name)
                os.replace(target, dest)
                say("moved %s to %s" % (name, dest))
            else:
                trash = tempfile.mkdtemp(dir=base, prefix=".kit-trash-")
                os.replace(target, os.path.join(trash, name))
                shutil.rmtree(trash, ignore_errors=True)
                say("removed %s" % name)
            removed.append(name)
        except Exception as exc:
            problems.append("%s: %s" % (name, exc))
            say("FAILED %s: %s" % (name, exc), err=True)
    return finish("removed", removed, [], problems)


def cmd_status(args, cat):
    names = installed_names(args.claude_dir)
    if not names:
        say("No skills installed by this tool.")
        return 0
    for name in names:
        skill = cat["by_name"].get(name)
        kind, rec, changed = inspect_target(args.claude_dir, name)
        if kind != "ours":
            continue
        if not os.path.isfile(os.path.join(skills_dir(args.claude_dir), name, "SKILL.md")):
            state = "missing"
        elif changed:
            state = "changed by you"
        elif skill is None:
            state = "ok (no longer in catalogue)"
        elif rec["sha256"] != skill["sha256"]:
            state = "update available"
        else:
            state = "ok"
        say("%-32s %s" % (name, state))
    return 0


def hook_commands(settings, event):
    """(matcher, command line, entry) of every command hook for one event."""
    hooks = settings.get("hooks") if isinstance(settings, dict) else None
    groups = hooks.get(event) if isinstance(hooks, dict) else None
    for group in groups if isinstance(groups, list) else []:
        entries = group.get("hooks") if isinstance(group, dict) else None
        for entry in entries if isinstance(entries, list) else []:
            if isinstance(entry, dict) and isinstance(entry.get("command"), str):
                args, line = entry.get("args"), entry["command"]
                if isinstance(args, list):  # started without a shell
                    line = " ".join(shlex.quote(str(a)) for a in [line] + args)
                yield str(group.get("matcher") or "*"), line, entry


def matches(matcher, tool):
    """Claude Code's rule: plain names are a list, anything else is a pattern."""
    if matcher == "*":
        return True
    if re.fullmatch(r"[\w\- ,|]+", matcher):
        return tool in (name.strip() for name in re.split(r"[|,]", matcher))
    try:
        return re.search(matcher, tool) is not None
    except re.error:
        return False


def script_paths(command):
    """Absolute paths of script files named in a hook command."""
    for match in re.finditer(r'"([^"]+)"|\'([^\']+)\'|([^\s"\';|&()]+)', command):
        path = os.path.expandvars(os.path.expanduser(next(g for g in match.groups() if g)))
        if os.path.isabs(path) and path.endswith((".py", ".sh", ".js", ".mjs", ".cjs", ".ts")):
            yield path


def cmd_doctor(args, cat):
    """Does the protection really work? Runs each command line that
    settings.json registers for kit-guard, unchanged and complete."""
    problems, notes, commands = [], [], []
    off = os.environ.get("KIT_GUARD_OFF", "")
    try:
        with open(os.path.join(args.claude_dir, "settings.json"), encoding="utf-8") as fh:
            settings = json.load(fh)
        if not isinstance(settings, dict):
            raise ValueError("not a JSON object")
    except FileNotFoundError:
        settings = {}
    except (OSError, ValueError, RecursionError) as exc:
        settings = {}
        problems.append("settings.json cannot be read: %s" % exc)
    if settings.get("disableAllHooks"):
        problems.append("settings.json switches all hooks off (disableAllHooks)")
    if isinstance(settings.get("env"), dict):
        off = str(settings["env"].get("KIT_GUARD_OFF", off))
    for event in settings["hooks"] if isinstance(settings.get("hooks"), dict) else ():
        commands += [(event,) + found for found in hook_commands(settings, event)]
    for path in sorted({p for _, _, line, _ in commands for p in script_paths(line)}):
        if not os.path.isfile(path):
            problems.append("a hook names a file that does not exist: %s" % path)

    guards, covered = [], []
    for event, matcher, line, entry in commands:
        paths = [p for p in script_paths(line) if os.path.basename(p) == "kit-guard.py"]
        if event != "PreToolUse" or not paths:
            continue
        guards += paths
        weak = [key for key in ("async", "asyncRewake", "if") if entry.get(key)]
        if weak:
            problems.append("kit-guard is registered with \"%s\", so it cannot protect every command" % weak[0])
            continue
        code, words = run_guard(line)
        if code == 2 and "kit-guard [no-verify]" in words:
            covered.append(matcher)
        else:
            problems.append("kit-guard does not block a test command (result: %s): %s" % (code, line))
    if not guards:
        problems.append("kit-guard is not registered. Merge the \"hooks\" block from settings.example.json")
    for tool in ("Bash", "Edit", "Write"):
        if covered and not any(matches(m, tool) for m in covered):
            problems.append("kit-guard is not registered for %s" % tool)
    for path in sorted({p for p in guards if os.path.isfile(p)}):
        with open(path, "rb") as mine, open(os.path.join(ROOT, "hooks", "kit-guard.py"), "rb") as kit:
            if mine.read() != kit.read():
                notes.append("your kit-guard differs from this kit's version. ./install.sh shows the difference")
    if "all" in [rule.strip().lower() for rule in off.split(",")]:
        problems.append("KIT_GUARD_OFF=all switches every rule off")
    elif off.strip():
        notes.append("switched off with KIT_GUARD_OFF: %s" % off)
    for name in installed_names(args.claude_dir):
        if inspect_target(args.claude_dir, name)[2]:
            notes.append("skill %s was changed after installation" % name)
    for text in problems:
        say("PROBLEM " + text)
    for text in notes:
        say("note    " + text)
    say("%d problem(s)." % len(problems) if problems else "OK: kit-guard is registered and blocks.")
    return 1 if problems else 0


def run_guard(line):
    """Send a forbidden command to the registered hook. Returns (exit code, stderr)."""
    sample = {"tool_name": "Bash", "tool_input": {"command": "git commit --no-verify -m x"}}
    env = {k: v for k, v in os.environ.items() if k != "KIT_GUARD_OFF"}
    try:
        done = subprocess.run(["/bin/sh", "-c", line], input=json.dumps(sample), env=env, text=True,
                              errors="replace", capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as exc:
        return type(exc).__name__, ""
    return done.returncode, done.stderr


def validate_catalog(cat):
    problems = []
    if cat.get("version") != 1:
        problems.append("version must be 1")
    for key, src in cat["sources"].items():
        if key == "kit":
            problems.append("source key 'kit' is reserved")
        if not REPO_RE.match(str(src.get("repo", ""))):
            problems.append("source %s: bad repo" % key)
        if not COMMIT_RE.match(str(src.get("commit", ""))):
            problems.append("source %s: commit must be 40 hex characters" % key)
        for field in ("license", "license_path", "url"):
            if not src.get(field):
                problems.append("source %s: missing %s" % (key, field))
    seen = set()
    for i, s in enumerate(cat["skills"]):
        name = s.get("name", "")
        tag = "skill #%d (%s)" % (i, name)
        if not NAME_RE.match(str(name)):
            problems.append("%s: invalid name" % tag)
        if name in seen:
            problems.append("%s: duplicate name" % tag)
        seen.add(name)
        if name in cat["packs"]:
            problems.append("%s: collides with a pack name" % tag)
        if s.get("pack") not in cat["packs"]:
            problems.append("%s: unknown pack" % tag)
        if s.get("source") != "kit" and s.get("source") not in cat["sources"]:
            problems.append("%s: unknown source" % tag)
        path = str(s.get("path", ""))
        if not path or path.startswith("/") or ".." in path.split("/"):
            problems.append("%s: bad path" % tag)
        if not SHA_RE.match(str(s.get("sha256", ""))):
            problems.append("%s: sha256 must be 64 hex characters" % tag)
        for field in ("files", "description_chars"):
            if not isinstance(s.get(field), int):
                problems.append("%s: %s must be an integer" % (tag, field))
        if not isinstance(s.get("requires", []), list):
            problems.append("%s: requires must be a list" % tag)
        if not s.get("summary"):
            problems.append("%s: missing summary" % tag)
    return problems


def cmd_verify_catalog(args, cat):
    problems = validate_catalog(cat)
    if problems:
        for p in problems:
            say("PROBLEM " + p, err=True)
        return 1  # the checks below rely on a sane schema
    for s in cat["skills"]:
        if s["source"] == "kit":
            path = os.path.join(ROOT, s["path"])
            if not os.path.isdir(path):
                problems.append("%s: bundled folder %s missing" % (s["name"], s["path"]))
            elif tree_hash(path, True) != s["sha256"]:
                problems.append("%s: bundled hash does not match" % s["name"])
            elif count_files(path, True) != s["files"]:
                problems.append("%s: bundled file count %d, catalogue says %d" % (s["name"], count_files(path, True), s["files"]))
    if not args.offline:
        fetcher = Fetcher(args.claude_dir, cat)
        os.makedirs(fetcher.cache, exist_ok=True)
        stage = tempfile.mkdtemp(dir=fetcher.cache, prefix="verify-")
        try:
            for s in cat["skills"]:
                if s["source"] == "kit":
                    continue
                try:
                    folder = stage_skill(cat, fetcher, s, os.path.join(stage, s["name"]))
                    if tree_hash(folder) != tree_hash(folder, True):  # status would call it changed
                        problems.append("%s: contains cache files such as __pycache__" % s["name"])
                    if count_files(folder) != s["files"]:
                        problems.append("%s: %d files, catalogue says %d" % (s["name"], count_files(folder), s["files"]))
                except Exception as exc:
                    problems.append("%s: %s" % (s["name"], exc))
        finally:
            shutil.rmtree(stage, ignore_errors=True)
    for p in problems:
        say("PROBLEM " + p, err=True)
    say("Catalogue OK: %d skills checked." % len(cat["skills"]) if not problems else "%d problem(s)." % len(problems))
    return 1 if problems else 0


# ---------------------------------------------------------------- main

def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--claude-dir", default=argparse.SUPPRESS, help="default: $CLAUDE_DIR or ~/.claude")
    parser = argparse.ArgumentParser(prog="kit.py", description="Install reviewed skill packs.", parents=[common])
    sub = parser.add_subparsers(dest="cmd", required=True)

    def add(name, fn, **kw):
        p = sub.add_parser(name, parents=[common], **kw)
        p.set_defaults(fn=fn)
        return p

    add("list", cmd_list, help="packs, or the skills of one pack").add_argument("pack", nargs="?")
    add("search", cmd_search, help="search skills").add_argument("words", nargs="+")
    add("info", cmd_info, help="details of one skill").add_argument("skill")
    p = add("install", cmd_install, help="install packs, skills or all")
    p.add_argument("targets", nargs="+")
    p.add_argument("--yes", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--replace", action="store_true", help="back up and replace existing folders")
    p = add("remove", cmd_remove, help="remove installed skills")
    p.add_argument("targets", nargs="+")
    p.add_argument("--yes", action="store_true")
    add("status", cmd_status, help="state of installed skills")
    p = add("update", cmd_update, help="reinstall skills whose catalogue hash changed")
    p.add_argument("targets", nargs="*")
    p.add_argument("--yes", action="store_true")
    p.add_argument("--force", action="store_true", help="also update locally changed skills (backed up first)")
    add("doctor", cmd_doctor, help="check that the guard hook is registered and works")
    add("verify-catalog", cmd_verify_catalog, help="maintainer check").add_argument("--offline", action="store_true")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    args.claude_dir = os.path.abspath(os.path.expanduser(
        getattr(args, "claude_dir", None) or os.environ.get("CLAUDE_DIR") or "~/.claude"))
    try:
        return args.fn(args, load_catalog())
    except UsageError as exc:
        say("error: %s" % exc, err=True)
        return 2
    except KeyboardInterrupt:
        say("interrupted", err=True)
        return 130
    except Exception as exc:  # one clean line instead of a traceback
        say("error: %s" % exc, err=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
