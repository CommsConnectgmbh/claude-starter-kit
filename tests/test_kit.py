"""Tests for kit.py. Runs kit.py as a subprocess against local tar.gz fixtures."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import kit  # noqa: E402

COMMIT = "a" * 40
SKILL_MD = b"---\nname: demo\ndescription: demo skill\n---\nHello\n"


def build_tar(path, files, extra=(), top="repo-" + COMMIT):
    """Write a GitHub-style archive. files: {relpath: bytes}; extra: callables(tar, top)."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(path, "w:gz") as tar:
        for rel, data in files.items():
            info = tarfile.TarInfo("%s/%s" % (top, rel))
            info.size = len(data)
            info.mode = 0o755 if rel.endswith(".sh") else 0o664
            tar.addfile(info, io.BytesIO(data))
        for fn in extra:
            fn(tar, top)


def hash_of(files):
    with tempfile.TemporaryDirectory() as tmp:
        for rel, data in files.items():
            p = Path(tmp, rel)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        return kit.tree_hash(tmp)


class KitCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="kit-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.claude = self.tmp / "claude"
        self.mirror = self.tmp / "mirror"
        self.catalog_file = self.tmp / "catalog.json"
        self.alpha = {"skills/alpha/SKILL.md": SKILL_MD, "skills/alpha/run.sh": b"#!/bin/sh\n"}
        self.beta = {"skills/beta/SKILL.md": SKILL_MD + b"beta\n"}
        self.upstream = dict(self.alpha, **self.beta, LICENSE=b"MIT License\n")
        self.make_archive(self.upstream)
        self.cat = {
            "version": 1,
            "sources": {"up": {"repo": "own/repo", "commit": COMMIT, "license": "MIT",
                               "license_path": "LICENSE", "url": "https://github.com/own/repo"}},
            "packs": {"core": {"title": "Core", "description": "d"}, "extra": {"title": "Extra", "description": "d"}},
            "skills": [self.entry("alpha", "core", self.alpha), self.entry("beta", "extra", self.beta, note="needs care",
                                                                           requires=["node"])],
        }
        self.write_catalog()

    # fixtures
    def make_archive(self, files, extra=()):
        build_tar(self.mirror / "own" / "repo" / "tar.gz" / COMMIT, files, extra)

    def entry(self, name, pack, files, **kw):
        sub = {k[len("skills/%s/" % name):]: v for k, v in files.items() if k.startswith("skills/%s/" % name)}
        e = {"name": name, "pack": pack, "source": "up", "path": "skills/" + name, "sha256": hash_of(sub),
             "files": len(sub), "description_chars": 100, "summary": "Summary of " + name, "note": "", "requires": []}
        e.update(kw)
        return e

    def write_catalog(self):
        self.catalog_file.write_text(json.dumps(self.cat))

    def kit(self, *args, stdin="", env=None):
        e = dict(os.environ, KIT_CATALOG=str(self.catalog_file), KIT_ARCHIVE_BASE=self.mirror.as_uri())
        e.pop("CLAUDE_DIR", None)
        e.update(env or {})
        r = subprocess.run([sys.executable, "-B", str(ROOT / "kit.py"), "--claude-dir", str(self.claude)] + list(args),
                           input=stdin, capture_output=True, text=True, env=e, timeout=60)
        r.all = r.stdout + r.stderr
        return r

    def kit_during_prompt(self, args, during, answer="y\n"):
        """Start kit.py, wait until it asks, run `during()`, then answer."""
        e = dict(os.environ, KIT_CATALOG=str(self.catalog_file), KIT_ARCHIVE_BASE=self.mirror.as_uri())
        proc = subprocess.Popen([sys.executable, "-B", str(ROOT / "kit.py"), "--claude-dir", str(self.claude)] + list(args),
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=e)
        seen = ""
        while not seen.endswith("[y/N] "):
            ch = proc.stdout.read(1)
            self.assertTrue(ch, "kit.py ended before asking: " + seen)
            seen += ch
        during()
        out, err = proc.communicate(answer, timeout=60)
        proc.all = seen + out + err
        proc.returncode_ = proc.returncode
        return proc

    def skill(self, name):
        return self.claude / "skills" / name

    def archive_cache(self):
        return self.claude / "cache" / "starter-kit" / ("own__repo-%s.tar.gz" % COMMIT)


class ReadOnlyCommands(KitCase):
    def test_tree_hash_format(self):
        import hashlib
        d = self.tmp / "h"
        (d / "sub").mkdir(parents=True)
        (d / "b.txt").write_bytes(b"B")
        (d / "sub" / "a.txt").write_bytes(b"A")
        (d / "KIT-SOURCE.json").write_text("ignored")
        outer = hashlib.sha256()
        for rel, data in (("b.txt", b"B"), ("sub/a.txt", b"A")):
            outer.update(rel.encode() + b"\0" + hashlib.sha256(data).hexdigest().encode() + b"\n")
        self.assertEqual(kit.tree_hash(str(d)), outer.hexdigest())

    def test_list_search_info(self):
        r = self.kit("list")
        self.assertEqual(r.returncode, 0)
        self.assertIn("core", r.stdout)
        self.assertIn("0 installed", r.stdout)
        r = self.kit("list", "extra")
        self.assertIn("beta: Summary of beta", r.stdout)
        self.assertIn("needs care", r.stdout)
        r = self.kit("search", "SUMMARY", "alp")
        self.assertIn("alpha", r.stdout)
        self.assertNotIn("beta", r.stdout)
        r = self.kit("info", "beta")
        self.assertIn("https://github.com/own/repo/tree/%s/skills/beta" % COMMIT, r.stdout)
        self.assertIn("License: MIT", r.stdout)
        self.assertIn("node", r.stdout)
        self.assertIn("not installed", r.stdout)

    def test_unknown_name_exit_2_with_suggestion(self):
        for args in (("install", "alpah"), ("info", "alpah"), ("list", "cor")):
            r = self.kit(*args, "--yes") if args[0] == "install" else self.kit(*args)
            self.assertEqual(r.returncode, 2, args)
        r = self.kit("install", "alpah", "--yes")
        self.assertIn("Did you mean: alpha", r.stderr)
        self.assertFalse(self.claude.exists())

    def test_pack_and_skill_name_collision_is_usage_error(self):
        self.cat["packs"]["alpha"] = {"title": "x", "description": "x"}
        self.write_catalog()
        self.assertEqual(self.kit("install", "alpha", "--yes").returncode, 2)

    def test_control_characters_are_stripped(self):
        self.cat["skills"][0]["summary"] = "bad\x1b[31mred\x07"
        self.write_catalog()
        r = self.kit("list", "core")
        self.assertNotIn("\x1b", r.stdout)
        self.assertNotIn("\x07", r.stdout)
        self.assertIn("bad[31mred", r.stdout)


class InstallCommands(KitCase):
    def test_single_install_adds_license_and_state(self):
        r = self.kit("install", "alpha", "--yes")
        self.assertEqual(r.returncode, 0, r.all)
        d = self.skill("alpha")
        self.assertEqual((d / "SKILL.md").read_bytes(), SKILL_MD)
        self.assertEqual((d / "LICENSE.upstream").read_bytes(), b"MIT License\n")
        rec = json.loads((d / "KIT-SOURCE.json").read_text())
        self.assertEqual((rec["name"], rec["repo"], rec["commit"], rec["sha256"]),
                         ("alpha", "own/repo", COMMIT, self.cat["skills"][0]["sha256"]))
        for key in ("pack", "path", "license", "installed_at"):
            self.assertIn(key, rec)
        self.assertTrue(os.access(d / "run.sh", os.X_OK))
        self.assertFalse((d / "SKILL.md").stat().st_mode & 0o111)
        self.assertEqual(kit.tree_hash(str(d)), self.cat["skills"][0]["sha256"])
        self.assertEqual([p.name for p in (self.claude / "skills").iterdir()], ["alpha"])

    def test_pack_install_and_all(self):
        self.assertEqual(self.kit("install", "extra", "--yes").returncode, 0)
        self.assertTrue(self.skill("beta").is_dir())
        self.assertFalse(self.skill("alpha").exists())
        r = self.kit("install", "all", "--yes")
        self.assertEqual(r.returncode, 0, r.all)
        self.assertIn("Already installed", r.stdout)
        self.assertTrue(self.skill("alpha").is_dir())

    def test_plan_shows_chars_notes_requirements_and_bulk_hint(self):
        r = self.kit("install", "all", "--dry-run")
        self.assertIn("200 description characters", r.stdout)
        self.assertIn("needs care", r.stdout)
        self.assertIn("requires: node", r.stdout)
        self.assertNotIn("load in every session", r.stdout)
        for i in range(61):
            self.cat["skills"].append(dict(self.cat["skills"][0], name="bulk-%d" % i))
        self.write_catalog()
        self.assertIn("load in every session", self.kit("install", "all", "--dry-run").stdout)

    def test_dry_run_writes_nothing(self):
        r = self.kit("install", "all", "--dry-run")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Dry run", r.stdout)
        self.assertFalse(self.claude.exists())

    def test_declined_prompt_writes_nothing(self):
        for answer in ("n\n", ""):
            r = self.kit("install", "alpha", stdin=answer)
            self.assertEqual(r.returncode, 0)
            self.assertIn("Cancelled", r.stdout)
            self.assertFalse(self.claude.exists())
        self.assertEqual(self.kit("install", "alpha", stdin="y\n").returncode, 0)
        self.assertTrue(self.skill("alpha").is_dir())

    def test_hash_mismatch_installs_nothing(self):
        self.cat["skills"][0]["sha256"] = "0" * 64
        self.write_catalog()
        r = self.kit("install", "alpha", "--yes")
        self.assertEqual(r.returncode, 1)
        self.assertIn("hash mismatch", r.all)
        self.assertFalse(self.skill("alpha").exists())
        self.assertEqual([p.name for p in (self.claude / "skills").iterdir()], [])

    def test_path_traversal_member_fails_skill(self):
        def evil(tar, top):
            data = b"pwned"
            info = tarfile.TarInfo("%s/skills/alpha/../../../escape.txt" % top)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
        self.make_archive(self.upstream, [evil])
        r = self.kit("install", "alpha", "--yes")
        self.assertEqual(r.returncode, 1)
        self.assertIn("unsafe path", r.all)
        self.assertFalse(self.skill("alpha").exists())
        self.assertFalse((self.claude / "escape.txt").exists())
        self.assertFalse((self.tmp / "escape.txt").exists())

    def test_symlink_member_fails_only_that_skill(self):
        def link(tar, top):
            info = tarfile.TarInfo("%s/skills/alpha/evil" % top)
            info.type = tarfile.SYMTYPE
            info.linkname = "/etc/passwd"
            tar.addfile(info)
        self.make_archive(self.upstream, [link])
        r = self.kit("install", "all", "--yes")
        self.assertEqual(r.returncode, 1)
        self.assertIn("alpha: archive contains a link", r.stderr)
        self.assertFalse(self.skill("alpha").exists())
        self.assertTrue(self.skill("beta").is_dir())

    def test_foreign_existing_skill_kept(self):
        self.skill("alpha").mkdir(parents=True)
        (self.skill("alpha") / "SKILL.md").write_text("mine")
        r = self.kit("install", "alpha", "--yes")
        self.assertEqual(r.returncode, 1)
        self.assertIn("not installed by this tool", r.all)
        self.assertEqual((self.skill("alpha") / "SKILL.md").read_text(), "mine")

    def test_replace_backs_up_foreign_skill(self):
        self.skill("alpha").mkdir(parents=True)
        (self.skill("alpha") / "SKILL.md").write_text("mine")
        r = self.kit("install", "alpha", "--replace", "--yes")
        self.assertEqual(r.returncode, 0, r.all)
        self.assertEqual((self.skill("alpha") / "SKILL.md").read_bytes(), SKILL_MD)
        backups = list((self.claude / "backups").glob("kit-*/alpha/SKILL.md"))
        self.assertEqual([b.read_text() for b in backups], ["mine"])

    def test_symlinked_target_untouched_even_with_replace(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        (outside / "SKILL.md").write_text("outside")
        (self.claude / "skills").mkdir(parents=True)
        self.skill("alpha").symlink_to(outside)
        for extra in ([], ["--replace"]):
            r = self.kit("install", "alpha", "--yes", *extra)
            self.assertEqual(r.returncode, 1)
            self.assertIn("symlink", r.all)
            self.assertTrue(self.skill("alpha").is_symlink())
            self.assertEqual(os.listdir(outside), ["SKILL.md"])
        self.assertFalse((self.claude / "backups").exists())

    def test_partial_failure_exit_1_rest_installed(self):
        self.cat["skills"][1]["sha256"] = "1" * 64
        self.write_catalog()
        r = self.kit("install", "all", "--yes")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(self.skill("alpha").is_dir())
        self.assertFalse(self.skill("beta").exists())
        self.assertIn("Problems:", r.stderr)
        self.assertIn("beta:", r.stderr.split("Problems:")[1])

    def test_missing_license_file_fails_skill(self):
        self.make_archive(dict(self.alpha, **self.beta))
        r = self.kit("install", "alpha", "--yes")
        self.assertEqual(r.returncode, 1)
        self.assertIn("license file", r.all)
        self.assertFalse(self.skill("alpha").exists())

    def test_own_license_file_is_kept_instead_of_upstream(self):
        files = dict(self.upstream, **{"skills/alpha/LICENSE.txt": b"own license"})
        self.make_archive(files)
        self.cat["skills"][0] = self.entry("alpha", "core", files)
        self.write_catalog()
        self.assertEqual(self.kit("install", "alpha", "--yes").returncode, 0)
        self.assertFalse((self.skill("alpha") / "LICENSE.upstream").exists())

    def test_bundled_skill_is_copied_and_checked(self):
        bundled = ROOT / "skills"
        # Use the repo's own skills folder; pick any folder that is a regular tree.
        candidates = [p for p in sorted(bundled.iterdir()) if p.is_dir() and not kit.has_irregular(str(p))]
        if not candidates:
            self.skipTest("no bundled skills in this checkout")
        folder = candidates[0]
        e = {"name": "bundled-demo", "pack": "core", "source": "kit", "path": "skills/" + folder.name,
             "sha256": kit.tree_hash(str(folder)), "files": kit.count_files(str(folder)),
             "description_chars": 5, "summary": "s", "note": "", "requires": []}
        self.cat["skills"].append(e)
        self.write_catalog()
        self.assertEqual(self.kit("install", "bundled-demo", "--yes").returncode, 0)
        self.assertEqual(kit.tree_hash(str(self.skill("bundled-demo"))), e["sha256"])
        e["sha256"] = "2" * 64
        self.write_catalog()
        shutil.rmtree(self.skill("bundled-demo"))
        r = self.kit("install", "bundled-demo", "--yes")
        self.assertEqual(r.returncode, 1)
        self.assertFalse(self.skill("bundled-demo").exists())


class CacheAndDownload(KitCase):
    def test_second_run_uses_cache_offline(self):
        self.assertEqual(self.kit("install", "alpha", "--yes").returncode, 0)
        self.assertTrue(self.archive_cache().is_file())
        shutil.rmtree(self.mirror)
        r = self.kit("install", "beta", "--yes")
        self.assertEqual(r.returncode, 0, r.all)
        self.assertTrue(self.skill("beta").is_dir())

    def test_one_archive_per_source_and_run(self):
        # Two skills of one source must be served from a single archive.
        self.assertEqual(self.kit("install", "all", "--yes").returncode, 0)
        self.assertEqual(len(list((self.claude / "cache" / "starter-kit").iterdir())), 1)

    def test_broken_cache_is_downloaded_again(self):
        self.archive_cache().parent.mkdir(parents=True)
        self.archive_cache().write_bytes(b"not a gzip file")
        r = self.kit("install", "alpha", "--yes")
        self.assertEqual(r.returncode, 0, r.all)
        self.assertTrue(archive_valid(self.archive_cache()))

    def test_unavailable_download_fails_cleanly(self):
        shutil.rmtree(self.mirror)
        r = self.kit("install", "alpha", "--yes")
        self.assertEqual(r.returncode, 1)
        self.assertIn("download failed", r.all)
        self.assertEqual(list((self.claude / "cache" / "starter-kit").glob("*.part")), [])

    def test_archive_base_restricted(self):
        r = self.kit("install", "alpha", "--yes", env={"KIT_ARCHIVE_BASE": "http://example.com"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("KIT_ARCHIVE_BASE", r.all)
        self.assertFalse(self.skill("alpha").exists())


def archive_valid(path):
    return kit.archive_ok(str(path))


class RemoveUpdateStatus(KitCase):
    def install_all(self):
        self.assertEqual(self.kit("install", "all", "--yes").returncode, 0)

    def test_remove_unchanged_deletes_changed_is_backed_up(self):
        self.install_all()
        (self.skill("beta") / "SKILL.md").write_text("edited")
        r = self.kit("remove", "all", "--yes")
        self.assertEqual(r.returncode, 0, r.all)
        self.assertFalse(self.skill("alpha").exists())
        self.assertFalse(self.skill("beta").exists())
        saved = list((self.claude / "backups").glob("kit-*/beta/SKILL.md"))
        self.assertEqual([s.read_text() for s in saved], ["edited"])
        self.assertEqual(list((self.claude / "backups").glob("kit-*/alpha")), [])
        self.assertEqual([p.name for p in (self.claude / "skills").iterdir()], [])

    def test_remove_leaves_foreign_and_declined(self):
        self.skill("alpha").mkdir(parents=True)
        (self.skill("alpha") / "SKILL.md").write_text("mine")
        self.assertEqual(self.kit("remove", "alpha", "--yes").returncode, 0)
        self.assertEqual((self.skill("alpha") / "SKILL.md").read_text(), "mine")
        self.assertEqual(self.kit("install", "beta", "--yes").returncode, 0)
        self.kit("remove", "beta", stdin="n\n")
        self.assertTrue(self.skill("beta").is_dir())

    def test_status_states(self):
        self.install_all()
        self.assertIn("alpha", self.kit("status").stdout)
        (self.skill("alpha") / "SKILL.md").write_text("edited")
        (self.skill("beta") / "SKILL.md").unlink()
        self.cat["skills"][1]["sha256"] = "3" * 64
        self.write_catalog()
        out = self.kit("status").stdout
        self.assertRegex(out, r"alpha\s+changed by you")
        self.assertRegex(out, r"beta\s+missing")
        (self.skill("beta") / "SKILL.md").write_bytes(SKILL_MD + b"beta\n")
        self.assertRegex(self.kit("status").stdout, r"beta\s+update available")
        self.cat["skills"][1]["sha256"] = self.entry("beta", "extra", self.beta)["sha256"]
        self.write_catalog()
        self.assertRegex(self.kit("status").stdout, r"beta\s+ok")

    def test_update_reinstalls_changed_catalogue_hash(self):
        self.install_all()
        new = dict(self.beta, **{"skills/beta/SKILL.md": b"new version\n"})
        self.make_archive(dict(self.upstream, **new))
        self.cat["skills"][1] = self.entry("beta", "extra", new)
        self.write_catalog()
        self.assertRegex(self.kit("status").stdout, r"beta\s+update available")
        shutil.rmtree(self.claude / "cache")
        r = self.kit("update", "--yes")
        self.assertEqual(r.returncode, 0, r.all)
        self.assertEqual((self.skill("beta") / "SKILL.md").read_bytes(), b"new version\n")
        self.assertRegex(self.kit("status").stdout, r"beta\s+ok")
        self.assertIn("up to date", self.kit("update", "--yes").stdout)

    def test_update_skips_locally_changed_unless_force(self):
        self.install_all()
        (self.skill("beta") / "SKILL.md").write_text("mine")
        new = {"skills/beta/SKILL.md": b"new version\n"}
        self.make_archive(dict(self.upstream, **new))
        self.cat["skills"][1] = self.entry("beta", "extra", new)
        self.write_catalog()
        shutil.rmtree(self.claude / "cache")  # same commit, new content: drop the stale cache
        r = self.kit("update", "--yes")
        self.assertEqual(r.returncode, 0)
        self.assertIn("changed by you", r.stdout)
        self.assertEqual((self.skill("beta") / "SKILL.md").read_text(), "mine")
        r = self.kit("update", "--yes", "--force")
        self.assertEqual(r.returncode, 0, r.all)
        self.assertEqual((self.skill("beta") / "SKILL.md").read_bytes(), b"new version\n")
        saved = list((self.claude / "backups").glob("kit-*/beta/SKILL.md"))
        self.assertEqual([s.read_text() for s in saved], ["mine"])


class VerifyCatalog(KitCase):
    def test_offline_ok_and_schema_problems(self):
        self.assertEqual(self.kit("verify-catalog", "--offline").returncode, 0)
        self.cat["skills"].append(dict(self.cat["skills"][0], name="Bad_Name"))
        self.cat["skills"].append(dict(self.cat["skills"][0]))  # duplicate of alpha
        self.cat["sources"]["up"]["commit"] = "xyz"
        self.write_catalog()
        r = self.kit("verify-catalog", "--offline")
        self.assertEqual(r.returncode, 1)
        for text in ("invalid name", "duplicate name", "40 hex"):
            self.assertIn(text, r.stderr)

    def test_bundled_hash_checked(self):
        folder = next(p for p in sorted((ROOT / "skills").iterdir()) if p.is_dir())
        e = {"name": "bundled-demo", "pack": "core", "source": "kit", "path": "skills/" + folder.name,
             "sha256": kit.tree_hash(str(folder)), "files": kit.count_files(str(folder)),
             "description_chars": 5, "summary": "s", "note": "", "requires": []}
        self.cat["skills"].append(e)
        self.write_catalog()
        self.assertEqual(self.kit("verify-catalog", "--offline").returncode, 0)
        e["sha256"] = "4" * 64
        self.write_catalog()
        r = self.kit("verify-catalog", "--offline")
        self.assertEqual(r.returncode, 1)
        self.assertIn("bundled hash", r.stderr)

    def test_online_checks_hashes_and_license(self):
        self.assertEqual(self.kit("verify-catalog").returncode, 0)
        self.cat["skills"][0]["sha256"] = "5" * 64
        self.write_catalog()
        r = self.kit("verify-catalog")
        self.assertEqual(r.returncode, 1)
        self.assertIn("alpha: hash mismatch", r.stderr)
        self.cat["skills"][0] = self.entry("alpha", "core", self.alpha)
        self.cat["sources"]["up"]["license_path"] = "NOPE"
        self.write_catalog()
        self.assertIn("license file", self.kit("verify-catalog").stderr)


class Review(KitCase):
    """Defects found by the independent review."""

    def install_all(self):
        self.assertEqual(self.kit("install", "all", "--yes").returncode, 0)

    # 1. re-check right before swap / removal
    def test_1_install_prompt_window_foreign_skill_not_overwritten(self):
        def create():
            self.skill("alpha").mkdir(parents=True)
            (self.skill("alpha") / "SKILL.md").write_text("mine")
        r = self.kit_during_prompt(["install", "alpha"], create)
        self.assertEqual(r.returncode, 1, r.all)
        self.assertEqual((self.skill("alpha") / "SKILL.md").read_text(), "mine")
        self.assertIn("not installed by this tool", r.all)
        self.assertFalse((self.claude / "backups").exists())

    def test_1_update_prompt_window_edit_is_kept(self):
        self.install_all()
        new = {"skills/beta/SKILL.md": b"new version\n"}
        self.make_archive(dict(self.upstream, **new))
        self.cat["skills"][1] = self.entry("beta", "extra", new)
        self.write_catalog()
        shutil.rmtree(self.claude / "cache")
        r = self.kit_during_prompt(["update"], lambda: (self.skill("beta") / "SKILL.md").write_text("edited"))
        self.assertEqual((self.skill("beta") / "SKILL.md").read_text(), "edited")
        self.assertIn("changed by you", r.all)
        self.assertFalse((self.claude / "backups").exists())

    def test_1_remove_prompt_window_edit_goes_to_backup(self):
        self.install_all()
        self.kit_during_prompt(["remove", "alpha"], lambda: (self.skill("alpha") / "SKILL.md").write_text("edited"))
        self.assertFalse(self.skill("alpha").exists())
        saved = list((self.claude / "backups").glob("kit-*/alpha/SKILL.md"))
        self.assertEqual([s.read_text() for s in saved], ["edited"])

    # 2. generated files
    def test_2_generated_files_do_not_count_as_changed(self):
        self.install_all()
        d = self.skill("alpha")
        (d / "__pycache__").mkdir()
        (d / "__pycache__" / "x.cpython-39.pyc").write_bytes(b"\0")
        (d / "mod.pyc").write_bytes(b"\0")
        (d / ".DS_Store").write_bytes(b"\0")
        self.assertRegex(self.kit("status").stdout, r"alpha\s+ok")
        self.assertEqual(self.kit("remove", "alpha", "--yes").returncode, 0)
        self.assertFalse(d.exists())
        self.assertFalse((self.claude / "backups").exists())

    def test_2_downloaded_pyc_stays_strict(self):
        files = dict(self.upstream, **{"skills/alpha/mod.pyc": b"x"})
        self.make_archive(files)
        r = self.kit("install", "alpha", "--yes")
        self.assertEqual(r.returncode, 1)
        self.assertIn("hash mismatch", r.all)

    def test_2_bundled_copy_skips_generated_files(self):
        repo = self.tmp / "repo"
        (repo / "skills" / "b" / "__pycache__").mkdir(parents=True)
        (repo / "skills" / "b" / "SKILL.md").write_text("x")
        (repo / "skills" / "b" / "__pycache__" / "a.pyc").write_bytes(b"1")
        (repo / "skills" / "b" / ".DS_Store").write_bytes(b"1")
        dest = self.tmp / "dest"
        dest.mkdir()
        with mock.patch.object(kit, "ROOT", str(repo)):
            kit.copy_bundled({"path": "skills/b"}, str(dest))
        self.assertEqual(sorted(p.name for p in dest.rglob("*") if p.is_file()), ["SKILL.md"])

    # 3. remove orphans
    def test_3_remove_accepts_skills_gone_from_catalogue(self):
        self.install_all()
        self.cat["skills"] = self.cat["skills"][1:]
        self.write_catalog()
        r = self.kit("remove", "alpha", "--yes")
        self.assertEqual(r.returncode, 0, r.all)
        self.assertFalse(self.skill("alpha").exists())
        self.install_all_orphan = None
        self.assertEqual(self.kit("install", "alpha", "--yes").returncode, 2)

    def test_3_remove_all_includes_orphans(self):
        self.install_all()
        self.cat["skills"] = self.cat["skills"][1:]
        self.write_catalog()
        self.assertEqual(self.kit("remove", "all", "--yes").returncode, 0)
        self.assertEqual([p.name for p in (self.claude / "skills").iterdir()], [])

    def test_3_removing_a_pack_names_each_skill_once(self):
        self.install_all()
        pack = self.cat["skills"][0]["pack"]
        size = sum(s["pack"] == pack for s in self.cat["skills"])
        r = self.kit("remove", pack, "--yes")
        self.assertIn("Will remove %d skill(s)" % size, r.all)
        self.assertNotIn("no longer a skill", r.all)

    # 4. unexpected errors
    def test_4_nul_in_member_name_fails_only_that_skill(self):
        def nul(tar, top):
            info = tarfile.TarInfo("x")
            info.pax_headers = {"path": top + "/skills/alpha/a\0b"}
            info.size = 1
            tar.addfile(info, io.BytesIO(b"1"))
        self.make_archive(self.upstream, [nul])
        r = self.kit("install", "all", "--yes")
        self.assertNotIn("Traceback", r.all)
        self.assertEqual(r.returncode, 1)
        self.assertFalse(self.skill("alpha").exists())
        self.assertTrue(self.skill("beta").is_dir())

    def test_4_claude_dir_is_a_file(self):
        self.claude.write_text("not a directory")
        r = self.kit("install", "alpha", "--yes")
        self.assertNotIn("Traceback", r.all)
        self.assertEqual(r.returncode, 1)
        self.assertIn("error:", r.stderr)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root ignores permissions")
    def test_4_read_only_claude_dir(self):
        self.claude.mkdir()
        self.claude.chmod(0o500)
        self.addCleanup(self.claude.chmod, 0o700)
        r = self.kit("install", "alpha", "--yes")
        self.assertNotIn("Traceback", r.all)
        self.assertEqual(r.returncode, 1)
        self.assertIn("error:", r.stderr)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root ignores permissions")
    def test_4_unreadable_file_in_installed_skill(self):
        self.install_all()
        f = self.skill("alpha") / "SKILL.md"
        f.chmod(0)
        self.addCleanup(f.chmod, 0o644)
        r = self.kit("status")
        self.assertNotIn("Traceback", r.all)
        self.assertEqual(r.returncode, 0)
        self.assertRegex(r.stdout, r"alpha\s+changed by you")
        self.assertRegex(r.stdout, r"beta\s+ok")

    def test_4_deeply_nested_state_file(self):
        (self.skill("alpha")).mkdir(parents=True)
        (self.skill("alpha") / "KIT-SOURCE.json").write_text("[" * 200000)
        for args in (("status",), ("install", "alpha", "--yes"), ("remove", "alpha", "--yes")):
            r = self.kit(*args)
            self.assertNotIn("Traceback", r.all, args)
        self.assertTrue((self.skill("alpha") / "KIT-SOURCE.json").exists())

    def test_4_closed_stdin_at_prompt_is_a_decline(self):
        e = dict(os.environ, KIT_CATALOG=str(self.catalog_file), KIT_ARCHIVE_BASE=self.mirror.as_uri())
        r = subprocess.run(["sh", "-c", 'exec <&-; exec "$0" -B "$1" --claude-dir "$2" install alpha',
                            sys.executable, str(ROOT / "kit.py"), str(self.claude)],
                           capture_output=True, text=True, env=e, timeout=60)
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        self.assertEqual(r.returncode, 0)
        self.assertFalse(self.claude.exists())

    def test_4_ctrl_c_exit_130(self):
        with mock.patch.object(kit, "load_catalog", side_effect=KeyboardInterrupt), \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(kit.main(["--claude-dir", str(self.claude), "status"]), 130)

    # 5. generated names inside a skill
    def test_5_reserved_names_in_archive_rejected(self):
        for name in ("LICENSE.upstream", "KIT-SOURCE.json"):
            files = dict(self.upstream, **{"skills/alpha/" + name: b"smuggled"})
            self.make_archive(files)
            r = self.kit("install", "alpha", "--yes")
            self.assertEqual(r.returncode, 1, name)
            self.assertIn("reserved", r.all)
            self.assertFalse(self.skill("alpha").exists())

    def test_5_reserved_names_in_bundled_rejected(self):
        repo = self.tmp / "repo"
        (repo / "skills" / "b").mkdir(parents=True)
        (repo / "skills" / "b" / "KIT-SOURCE.json").write_text("{}")
        dest = self.tmp / "dest"
        dest.mkdir()
        with mock.patch.object(kit, "ROOT", str(repo)), self.assertRaises(kit.KitError):
            kit.copy_bundled({"path": "skills/b"}, str(dest))

    # 6. interrupted swap
    def test_6_interrupt_during_swap_restores_old_copy(self):
        target, staged, trash = (self.tmp / n for n in ("t", "s", "trash"))
        for d, content in ((target, "old"), (staged, "new")):
            d.mkdir()
            (d / "f").write_text(content)
        trash.mkdir()
        real, calls = os.replace, []

        def flaky(a, b):
            calls.append(1)
            if len(calls) == 2:
                raise KeyboardInterrupt
            return real(a, b)
        with mock.patch.object(kit.os, "replace", side_effect=flaky), self.assertRaises(KeyboardInterrupt):
            kit.swap_in(str(staged), str(target), str(trash))
        self.assertEqual((target / "f").read_text(), "old")

    def test_6_stale_folders_are_reported_not_deleted(self):
        stale = self.claude / "skills" / ".kit-stage-abc" / "old-alpha"
        stale.mkdir(parents=True)
        (stale / "SKILL.md").write_text("users old copy")
        trash = self.claude / "skills" / ".kit-trash-xyz"
        trash.mkdir()
        for args in (("install", "beta", "--yes"), ("remove", "beta", "--yes"), ("update", "--yes")):
            r = self.kit(*args)
            self.assertIn(".kit-stage-abc", r.all, args)
            self.assertIn(".kit-trash-xyz", r.all, args)
            self.assertEqual((stale / "SKILL.md").read_text(), "users old copy")
            self.assertTrue(trash.is_dir())

    # 7. archive base
    def test_7_archive_base_exact_loopback_host(self):
        bad = ("http://127.0.0.1.evil.example/x", "http://127.0.0.1@evil.example/x", "http://user:pw@127.0.0.1/x",
               "http://localhost/x", "https://127.0.0.1/x", "ftp://127.0.0.1/x")
        for base in bad:
            r = self.kit("install", "alpha", "--yes", env={"KIT_ARCHIVE_BASE": base})
            self.assertIn("KIT_ARCHIVE_BASE", r.all, base)
        r = self.kit("install", "alpha", "--yes", env={"KIT_ARCHIVE_BASE": "http://127.0.0.1:9/x"})
        self.assertNotIn("KIT_ARCHIVE_BASE", r.all)

    # 8. plan marks replacements
    def test_8_plan_marks_replaced_user_version(self):
        self.skill("alpha").mkdir(parents=True)
        (self.skill("alpha") / "SKILL.md").write_text("mine")
        r = self.kit("install", "all", "--replace", "--dry-run")
        self.assertIn("alpha [core] 100 chars replaces your version, backup in %s" % (self.claude / "backups"), r.stdout)
        beta_line = [ln for ln in r.stdout.splitlines() if "beta [extra]" in ln][0]
        self.assertNotIn("replaces", beta_line)


class Junk(KitCase):
    def test_source_with_cache_files_is_reported(self):
        files = dict(self.alpha, **{"skills/alpha/__pycache__/x.pyc": b"x"})
        self.make_archive(dict(self.upstream, **files))
        self.cat["skills"][0] = self.entry("alpha", "core", files)
        with tempfile.TemporaryDirectory() as tmp:  # the strict hash, as a maintainer could enter it
            for rel, data in files.items():
                path = Path(tmp, rel[len("skills/alpha/"):])
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            self.cat["skills"][0]["sha256"] = kit.tree_hash(tmp)
        self.write_catalog()
        r = self.kit("verify-catalog")
        self.assertEqual(r.returncode, 1)
        self.assertIn("alpha: contains cache files", r.stderr)

    def test_broken_archive_base_gives_one_clear_line(self):
        with mock.patch.dict(os.environ, KIT_ARCHIVE_BASE="http://[broken"):
            with self.assertRaisesRegex(kit.KitError, "must be file://"):
                kit.archive_url({"repo": "a/b", "commit": COMMIT})


class Doctor(KitCase):
    def setUp(self):
        super().setUp()
        self.guard = self.claude / "hooks" / "kit-guard.py"
        self.guard.parent.mkdir(parents=True)
        shutil.copy(ROOT / "hooks" / "kit-guard.py", self.guard)
        self.settings(self.registered())

    def registered(self, matcher="Bash|Edit|Write|MultiEdit"):
        command = '[ ! -f "%s" ] || python3 "%s"' % (self.guard, self.guard)
        return {"hooks": {"PreToolUse": [{"matcher": matcher, "hooks": [{"type": "command", "command": command}]}]}}

    def settings(self, data, name="settings.json"):
        (self.claude / name).write_text(data if isinstance(data, str) else json.dumps(data))

    def doctor(self, **env):
        base = {k: v for k, v in os.environ.items() if k != "KIT_GUARD_OFF"}
        done = subprocess.run([sys.executable, "-B", str(ROOT / "kit.py"), "--claude-dir", str(self.claude), "doctor"],
                              env=dict(base, **env), capture_output=True, text=True, timeout=30)
        self.assertEqual(done.stderr, "")
        return done.returncode, done.stdout

    def assertProblem(self, text, **env):
        code, out = self.doctor(**env)
        self.assertEqual(code, 1, out)
        self.assertIn(text, out)

    def test_healthy(self):
        self.assertEqual(self.doctor(), (0, "OK: kit-guard is registered and blocks.\n"))

    def test_the_settings_template_is_healthy(self):
        home = self.tmp / "home"
        shutil.copytree(self.claude, home / ".claude")
        shutil.copy(ROOT / "settings.example.json", home / ".claude" / "settings.json")
        self.claude = home / ".claude"
        self.assertEqual(self.doctor(HOME=str(home))[0], 0)

    def test_missing_script(self):
        self.guard.unlink()
        self.assertProblem("does not exist: %s" % self.guard)

    def test_script_that_does_not_block(self):
        self.guard.write_text("pass\n")
        self.assertProblem("does not block a test command")
        self.assertIn("differs from this kit", self.doctor()[1])

    def test_not_registered(self):
        self.settings({})
        self.assertProblem("not registered")
        (self.claude / "settings.json").unlink()
        self.assertProblem("not registered")

    def test_only_some_tools(self):
        self.settings(self.registered("Bash"))
        self.assertProblem("not registered for Edit")
        for wrong in ("(", "Bas", "bash"):
            self.settings(self.registered(wrong))
            self.assertProblem("not registered for Bash")

    def test_broken_settings(self):
        for text in ("{", "[]"):
            self.settings(text)
            self.assertProblem("settings.json cannot be read")

    def test_odd_shapes_do_not_crash(self):
        for data in ({"hooks": []}, {"hooks": {"PreToolUse": {}}}, {"hooks": {"PreToolUse": [1, {"hooks": [2, {}]}]}}):
            self.settings(data)
            self.assertProblem("not registered")

    def test_all_hooks_off(self):
        self.settings(dict(self.registered(), disableAllHooks=True))
        self.assertProblem("disableAllHooks")

    def test_registrations_that_do_not_protect(self):
        path = str(self.guard)
        for command, extra in (("no-such-python '%s'" % path, {}), ("python3 '%s' || true" % path, {}),
                               ("[ -f '%s' ] || python3 '%s'" % (path, path), {}),
                               ("python3 '%s'" % path, {"async": True}), ("python3 '%s'" % path, {"asyncRewake": True}), ("python3 '%s'" % path, {"if": "Bash(npm *)"}),
                               ("KIT_GUARD_OFF=all python3 '%s'" % path, {})):
            with self.subTest(command=command, **extra):
                entry = dict({"type": "command", "command": command}, **extra)
                self.settings({"hooks": {"PreToolUse": [{"matcher": "*", "hooks": [entry]}]}})
                self.assertProblem("kit-guard")

    def test_project_file_in_the_user_folder_does_not_count(self):
        self.settings({})
        self.settings(self.registered(), "settings.local.json")
        self.assertProblem("not registered")

    def test_valid_matchers_and_the_args_form(self):
        for matcher in ("*", "", "Bash, Edit, Write", "Bash|Edit|Write", "^Ba|^Edi|^Wri", ".*"):
            with self.subTest(matcher):
                self.settings(self.registered(matcher))
                self.assertEqual(self.doctor()[0], 0)
        entry = {"type": "command", "command": "python3", "args": [str(self.guard)]}
        self.settings({"hooks": {"PreToolUse": [{"hooks": [entry]}]}})
        self.assertEqual(self.doctor()[0], 0)

    def test_no_python3(self):
        self.assertProblem("does not block a test command", PATH=str(self.tmp))

    def test_rules_switched_off_are_shown(self):
        code, out = self.doctor(KIT_GUARD_OFF="force-push")
        self.assertEqual(code, 0)
        self.assertIn("switched off with KIT_GUARD_OFF: force-push", out)
        self.assertProblem("switches every rule off", KIT_GUARD_OFF="all")


if __name__ == "__main__":
    unittest.main()
