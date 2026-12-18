import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "skill_audit.py")


def skill_md(name="alpha", desc="Does alpha things", body="Body.\n", raw=None):
    if raw is not None:
        return raw
    return "---\nname: %s\ndescription: %s\n---\n%s" % (name, desc, body)


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = os.path.join(self._tmp.name, "skills")
        os.mkdir(self.root)

    def make(self, folder, content, root=None, binary=False):
        d = os.path.join(root or self.root, folder)
        os.makedirs(d, exist_ok=True)
        if content is not None:
            with open(os.path.join(d, "SKILL.md"), "wb" if binary else "w", **({} if binary else {"newline": ""})) as fh:
                fh.write(content)
        return d

    def run_cli(self, *args, env=None, timeout=60):
        e = dict(os.environ, **(env or {}))
        return subprocess.run([sys.executable, "-B", SCRIPT] + list(args), capture_output=True, text=True,
                              encoding="utf-8", errors="replace", env=e, timeout=timeout)

    def audit(self, *extra, roots=None):
        args = []
        for r in roots or [self.root]:
            args += ["--root", r]
        p = self.run_cli(*args, "--json", *extra)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def codes(self, report, skill=None):
        return sorted(f["code"] for f in report["findings"] if skill is None or f["skill"] == skill)

    def desc_of(self, report, folder):
        return next(s for s in report["skills"] if s["folder"] == folder)["description_chars"]


class FindingTests(Base):
    def test_clean_skill_has_no_findings(self):
        self.make("alpha", skill_md())
        self.assertEqual(self.audit()["findings"], [])

    def test_no_skill_md(self):
        self.make("alpha", skill_md())
        self.make("empty", None)
        r = self.audit()
        self.assertEqual(self.codes(r), ["NO_SKILL_MD"])
        self.assertEqual(r["summary"]["skills"], 1)

    def test_hidden_entries_skipped(self):
        self.make(".hidden", None)
        self.make("alpha", skill_md())
        self.assertEqual(self.audit()["findings"], [])

    def test_no_frontmatter(self):
        self.make("alpha", "# Just text\n")
        self.make("beta", "---\nname: beta\n")  # never closed
        r = self.audit()
        self.assertEqual(self.codes(r, "alpha"), ["NO_FRONTMATTER"])
        self.assertEqual(self.codes(r, "beta"), ["NO_FRONTMATTER"])
        self.make("gamma", skill_md("gamma"))
        self.assertNotIn("NO_FRONTMATTER", self.codes(self.audit(), "gamma"))

    def test_no_name_and_no_description(self):
        self.make("alpha", "---\ndescription: x\n---\n")
        self.make("beta", "---\nname: beta\n---\n")
        self.make("gamma", "---\nname: gamma\ndescription:\n---\n")
        r = self.audit()
        self.assertEqual(self.codes(r, "alpha"), ["NO_NAME"])
        self.assertEqual(self.codes(r, "beta"), ["NO_DESCRIPTION"])
        self.assertEqual(self.codes(r, "gamma"), ["NO_DESCRIPTION"])

    def test_name_mismatch(self):
        self.make("alpha", skill_md("other"))
        self.make("beta", skill_md("beta"))
        r = self.audit()
        self.assertEqual(self.codes(r, "alpha"), ["NAME_MISMATCH"])
        self.assertEqual(self.codes(r, "beta"), [])

    def test_name_invalid(self):
        self.make("Alpha_One", skill_md("Alpha_One"))
        long = "a" * 65
        self.make(long, skill_md(long))
        self.make("ok-name-2", skill_md("ok-name-2"))
        self.make("bad--dash", skill_md("bad--dash"))
        r = self.audit()
        self.assertEqual(self.codes(r, "Alpha_One"), ["NAME_INVALID"])
        self.assertEqual(self.codes(r, long), ["NAME_INVALID"])
        self.assertEqual(self.codes(r, "bad--dash"), ["NAME_INVALID"])
        self.assertEqual(self.codes(r, "ok-name-2"), [])

    def test_description_too_long(self):
        self.make("alpha", skill_md(desc="x" * 1025))
        self.make("beta", skill_md("beta", desc="x" * 1024))
        r = self.audit()
        self.assertEqual(self.codes(r, "alpha"), ["DESCRIPTION_TOO_LONG"])
        self.assertEqual(self.codes(r, "beta"), [])

    def test_duplicate_name_across_roots(self):
        other = os.path.join(self._tmp.name, "second")
        os.mkdir(other)
        self.make("alpha", skill_md("alpha"))
        self.make("alpha", skill_md("alpha"), root=other)
        self.make("beta", skill_md("alpha"))  # same name in a different folder
        r = self.audit(roots=[self.root, other])
        self.assertEqual(self.codes(r).count("DUPLICATE_NAME"), 3)

    def test_unique_names_no_duplicate(self):
        self.make("alpha", skill_md())
        self.make("beta", skill_md("beta"))
        self.assertNotIn("DUPLICATE_NAME", self.codes(self.audit()))

    def test_symlinked_duplicate_counted_once(self):
        real = self.make("alpha", skill_md())
        os.symlink(real, os.path.join(self.root, "alias"))
        other = os.path.join(self._tmp.name, "second")
        os.mkdir(other)
        os.symlink(real, os.path.join(other, "alpha"))
        r = self.audit(roots=[self.root, other])
        self.assertEqual(r["summary"]["skills"], 1)
        self.assertNotIn("DUPLICATE_NAME", self.codes(r))

    def test_dangling_symlink(self):
        os.symlink(os.path.join(self._tmp.name, "nowhere"), os.path.join(self.root, "ghost"))
        self.make("alpha", skill_md())
        r = self.audit()
        self.assertEqual(self.codes(r, "ghost"), ["BROKEN_LINK"])
        self.assertEqual(r["summary"]["skills"], 1)

    def test_symlink_to_directory_is_a_skill(self):
        real = self.make("real-one", skill_md("real-one"), root=self._tmp.name)
        os.symlink(real, os.path.join(self.root, "real-one"))
        r = self.audit()
        self.assertEqual(r["summary"]["skills"], 1)
        self.assertEqual(r["findings"], [])

    def test_markdown_link_broken_and_valid(self):
        body = "[ok](refs/a.md) [bad](refs/missing.md) ![img](img/none.png#x)\n"
        d = self.make("alpha", skill_md(body=body))
        os.makedirs(os.path.join(d, "refs"))
        open(os.path.join(d, "refs", "a.md"), "w").close()
        r = self.audit()
        details = sorted(f["detail"] for f in r["findings"] if f["code"] == "BROKEN_LINK")
        self.assertEqual(details, ["img/none.png#x", "refs/missing.md"])

    def test_markdown_link_ignored_forms(self):
        body = ("[a](https://x.io/a) [b](mailto:a@b.c) [c](#anchor) [d](/abs/p) [e](~/p) "
                "[g](path/{name}.md) [h](p/$VAR) [i](http://x)\n"
                "`[j](inline.md)`\n```\n[k](fenced.md)\n```\n~~~\n[l](tilde.md)\n~~~\n")
        self.make("alpha", skill_md(body=body))
        self.assertEqual(self.audit()["findings"], [])

    def test_link_in_frontmatter_ignored_and_after_fence_checked(self):
        body = "```\ncode\n```\n[late](late.md)\n"
        self.make("alpha", skill_md(desc="see [x](nope.md)", body=body))
        r = self.audit()
        self.assertEqual([f["detail"] for f in r["findings"]], ["late.md"])

    def test_body_long(self):
        self.make("alpha", skill_md(body="line\n" * 497))  # 4 header lines + 497 = 501
        self.make("beta", skill_md("beta", body="line\n" * 496))  # 500
        r = self.audit()
        self.assertEqual(self.codes(r, "alpha"), ["BODY_LONG"])
        self.assertEqual(self.codes(r, "beta"), [])

    def test_unreadable_bad_encoding(self):
        self.make("alpha", b"---\nname: alpha\n---\n\xff\xfe\x80bad", binary=True)
        self.make("beta", skill_md("beta"))
        r = self.audit()
        self.assertEqual(self.codes(r, "alpha"), ["UNREADABLE"])
        self.assertEqual(self.codes(r, "beta"), [])

    @unittest.skipIf(os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0), "needs permission checks")
    def test_unreadable_permission(self):
        d = self.make("alpha", skill_md())
        p = os.path.join(d, "SKILL.md")
        os.chmod(p, 0)
        self.addCleanup(os.chmod, p, 0o644)
        self.assertEqual(self.codes(self.audit(), "alpha"), ["UNREADABLE"])


class ParserTests(Base):
    def one(self, raw):
        self.make("alpha", raw, root=self.root)
        r = self.audit()
        return r, self.desc_of(r, "alpha")

    def test_block_scalars(self):
        cases = {
            ">": "---\nname: alpha\ndescription: >\n  one two\n  three\n\n  four\n---\n",   # "one two three\nfour"
            ">-": "---\nname: alpha\ndescription: >-\n  one two\n  three\n---\n",          # "one two three"
            "|": "---\nname: alpha\ndescription: |\n  one two\n  three\n---\n",            # "one two\nthree"
            "|-": "---\nname: alpha\ndescription: |-\n    one\n      two\n---\n",         # "one\n  two"
        }
        expected = {">": len("one two three\nfour"), ">-": len("one two three"), "|": len("one two\nthree"),
                    "|-": len("one\n  two")}
        for style, raw in cases.items():
            with self.subTest(style=style):
                _, n = self.one(raw)
                self.assertEqual(n, expected[style])

    def test_block_scalar_followed_by_other_key(self):
        r, n = self.one("---\ndescription: >\n  abc\n  def\nname: alpha\n---\n")
        self.assertEqual(n, 7)
        self.assertEqual(r["findings"], [])

    def test_plain_multiline_continuation(self):
        _, n = self.one("---\nname: alpha\ndescription: first part\n  second part\n---\n")
        self.assertEqual(n, len("first part second part"))

    def test_plain_with_colon_and_comment(self):
        _, n = self.one("---\nname: alpha\ndescription: use when: a, b  # note\n---\n")
        self.assertEqual(n, len("use when: a, b"))

    def test_colon_in_quotes(self):
        for raw, expect in [
            ('---\nname: alpha\ndescription: "Use when: user says \\"go\\": now"\n---\n', 'Use when: user says "go": now'),
            ("---\nname: alpha\ndescription: 'It''s here: yes # not comment'\n---\n", "It's here: yes # not comment"),
            ('---\nname: "alpha"\ndescription: "a: b"\n---\n', "a: b"),
            ("---\nname: 'alpha'\ndescription: 'multi\n  line: text'\n---\n", "multi line: text"),
        ]:
            with self.subTest(raw=raw):
                r, n = self.one(raw)
                self.assertEqual(n, len(expect))
                self.assertEqual(r["findings"], [])

    def test_crlf_and_bom(self):
        raw = "\ufeff---\r\nname: alpha\r\ndescription: >\r\n  folded\r\n  text\r\n---\r\nBody [x](gone.md)\r\n"
        r, n = self.one(raw)
        self.assertEqual(n, len("folded text"))
        self.assertEqual(self.codes(r), ["BROKEN_LINK"])

    def test_only_first_duplicate_key_and_other_keys_ignored(self):
        _, n = self.one("---\nname: alpha\ntags: [a: b]\ndescription: abc\ndescription: longer text\n---\n")
        self.assertEqual(n, 3)


class OverlapTests(Base):
    def test_overlap_found_and_unrelated_not(self):
        self.make("one", skill_md("one", "Review pull requests for security vulnerabilities and report findings"))
        self.make("two", skill_md("two", "Review pull requests for security vulnerabilities and list findings"))
        self.make("three", skill_md("three", "Generate colorful banners for social media campaigns"))
        r = self.audit()
        pairs = [(p["a"], p["b"]) for p in r["overlaps"]]
        self.assertEqual(pairs, [("one", "two")])
        self.assertGreater(r["overlaps"][0]["score"], 0.5)
        self.assertEqual(r["summary"]["overlap_pairs_cut_off"], 0)

    def test_threshold_filters(self):
        self.make("one", skill_md("one", "Review pull requests for security vulnerabilities and report findings"))
        self.make("two", skill_md("two", "Review pull requests for security vulnerabilities and list findings"))
        self.assertEqual(self.audit("--similarity", "1.0")["overlaps"], [])

    def test_cut_off_reported(self):
        for n in ("a", "b", "c", "d"):
            self.make("skill-" + n, skill_md("skill-" + n, "Review pull requests for security vulnerabilities"))
        r = self.audit("--max-pairs", "2")
        self.assertEqual(len(r["overlaps"]), 2)
        self.assertEqual(r["summary"]["overlap_pairs_total"], 6)
        self.assertEqual(r["summary"]["overlap_pairs_cut_off"], 4)
        p = self.run_cli("--root", self.root, "--max-pairs", "2")
        self.assertIn("4 more pair(s) cut off", p.stdout)

    def test_stop_words_do_not_create_overlap(self):
        self.make("one", skill_md("one", "the and for with this that from"))
        self.make("two", skill_md("two", "the and for with this that from"))
        self.assertEqual(self.audit()["overlaps"], [])

    def test_order_is_deterministic(self):
        for n in ("c", "a", "b"):
            self.make("skill-" + n, skill_md("skill-" + n, "Review pull requests for security vulnerabilities"))
        first = self.run_cli("--root", self.root).stdout
        self.assertEqual(first, self.run_cli("--root", self.root).stdout)
        self.assertLess(first.index("`skill-a` / `skill-b`"), first.index("`skill-b` / `skill-c`"))


class CliTests(Base):
    def test_exit_2_cases(self):
        self.assertEqual(self.run_cli("--root", os.path.join(self._tmp.name, "missing")).returncode, 2)
        self.assertEqual(self.run_cli("--bogus").returncode, 2)
        self.assertEqual(self.run_cli("--root", self.root, "--similarity", "2").returncode, 2)
        self.assertEqual(self.run_cli("--root", self.root, "--max-pairs", "-1").returncode, 2)
        self.assertEqual(self.run_cli(env={"CLAUDE_DIR": os.path.join(self._tmp.name, "none")}).returncode, 2)

    def test_exit_0_with_findings(self):
        self.make("alpha", "no frontmatter")
        self.assertEqual(self.run_cli("--root", self.root).returncode, 0)

    def test_claude_dir_default(self):
        cd = os.path.join(self._tmp.name, "claude")
        self.make("alpha", skill_md(), root=os.path.join(cd, "skills"))
        p = self.run_cli("--json", env={"CLAUDE_DIR": cd})
        self.assertEqual(json.loads(p.stdout)["summary"]["skills"], 1)

    def test_existing_and_missing_root_mixed(self):
        self.make("alpha", skill_md())
        p = self.run_cli("--root", self.root, "--root", os.path.join(self._tmp.name, "missing"))
        self.assertEqual(p.returncode, 0)
        self.assertIn("does not exist", p.stderr)

    def test_json_shape_and_summary(self):
        self.make("alpha", skill_md("alpha", "abc"))
        self.make("beta", skill_md("beta", "abcdef", body="one two three\n"))
        r = self.audit()
        self.assertEqual(list(r), ["summary", "skills", "findings", "overlaps"])
        s = r["summary"]
        self.assertEqual(s["skills"], 2)
        self.assertEqual(s["description_chars_total"], 9)
        self.assertEqual([d["skill"] for d in s["longest_descriptions"]], ["beta", "alpha"])
        self.assertGreater(s["skill_md_words"], 5)
        self.assertEqual({"folder", "path", "name", "description_chars", "manual_only", "lines", "words"}, set(r["skills"][0]))

    def test_longest_descriptions_capped_at_10(self):
        for i in range(12):
            self.make("s%02d" % i, skill_md("s%02d" % i, "d" * (i + 1)))
        self.assertEqual(len(self.audit()["summary"]["longest_descriptions"]), 10)

    def test_text_output_is_markdown_without_body_content(self):
        self.make("alpha", skill_md(body="SECRET-BODY-TEXT [x](gone.md)\n"))
        out = self.run_cli("--root", self.root).stdout
        self.assertTrue(out.startswith("# Skill audit"))
        self.assertIn("BROKEN_LINK", out)
        self.assertNotIn("SECRET-BODY-TEXT", out)

    def test_control_characters_stripped(self):
        self.make("alpha", skill_md(raw='---\nname: "al\\x1bpha\\u0007\\r"\ndescription: d\n---\n'.replace("\\x1b", "\x1b")))
        p = self.run_cli("--root", self.root)
        self.assertNotIn("\x1b", p.stdout)
        self.assertNotIn("\x07", p.stdout)
        self.assertNotIn("\r", p.stdout)

    def test_tree_unchanged(self):
        d = self.make("alpha", skill_md(body="[x](gone.md)\n"))
        os.symlink(d, os.path.join(self.root, "alias"))
        self.make("beta", None)
        before = snapshot(self._tmp.name)
        self.run_cli("--root", self.root)
        self.run_cli("--root", self.root, "--json")
        self.assertEqual(before, snapshot(self._tmp.name))


class ReviewFixTests(Base):
    def test_manual_only_excluded_from_offered_characters(self):
        self.make("alpha", "---\nname: alpha\ndescription: abcdefghij\ndisable-model-invocation: true\n---\n")
        self.make("beta", "---\nname: beta\ndescription: abcde\ndisable-model-invocation: false\n---\n")
        self.make("gamma", "---\nname: gamma\ndescription: abc\n---\n")
        self.make("delta", "---\nname: delta\ndescription: ab\ndisable-model-invocation: \"True\"\n---\n")
        r = self.audit()
        s = r["summary"]
        self.assertEqual(s["description_chars_total"], 20)
        self.assertEqual(s["description_chars_offered"], 8)
        self.assertEqual(s["skills_manual_only"], 2)
        flags = {x["folder"]: x["manual_only"] for x in r["skills"]}
        self.assertEqual(flags, {"alpha": True, "beta": False, "gamma": False, "delta": True})
        out = self.run_cli("--root", self.root).stdout
        self.assertIn("Description characters offered to the model in every session (2 manual-only skills excluded): 8", out)
        self.assertIn("20", out)

    def test_non_utf8_stdout_does_not_crash(self):
        self.make("alpha", skill_md(body="[x](\u2192.md)\n"))
        p = self.run_cli("--root", self.root, env={"PYTHONIOENCODING": "cp1252"})
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("\u2192.md", p.stdout)
        p = self.run_cli("--root", os.path.join(self._tmp.name, "\u2192missing"), env={"PYTHONIOENCODING": "cp1252"})
        self.assertEqual(p.returncode, 2)
        self.assertNotIn("Traceback", p.stderr)

    def test_placeholder_targets_not_broken(self):
        body = "[Title](url) [a](Link) [b](path) [c](file) [d](target)\n[e](file.md)\n[f](url/x)\n[g](other)\n"
        self.make("alpha", skill_md(body=body))
        details = sorted(f["detail"] for f in self.audit()["findings"])
        self.assertEqual(details, ["file.md", "other", "url/x"])

    def test_balanced_parentheses_in_target(self):
        d = self.make("alpha", skill_md(body="[a](f(1).md) [b](g(2).md) [c](h.md) text\n"))
        open(os.path.join(d, "f(1).md"), "w").close()
        open(os.path.join(d, "h.md"), "w").close()
        details = [f["detail"] for f in self.audit()["findings"]]
        self.assertEqual(details, ["g(2).md"])

    def test_fence_length_and_character_respected(self):
        body = ("````\n```\n[x](hidden1.md)\n```\n[y](hidden2.md)\n````\n"
                "~~~~\n~~~\n[v](hidden3.md)\n~~~~\n"
                "```\n~~~\n[w](hidden4.md)\n```\n"
                "[z](shown.md)\n")
        self.make("alpha", skill_md(body=body))
        self.assertEqual([f["detail"] for f in self.audit()["findings"]], ["shown.md"])

    def test_unclosed_fence_hides_rest_and_short_close_does_not_close(self):
        self.make("alpha", skill_md(body="````\n```\n[x](hidden.md)\n"))
        self.assertEqual(self.audit()["findings"], [])

    def test_hostile_input_is_fast(self):
        for n, chunk in enumerate(["[" * 1_000_000, "[" * 200_000, "[a](x" * 200_000, "[a](" * 250_000,
                                   "`" * 1_000_000, "[a](<" * 200_000, "[a]( " * 200_000, "`a``b```c" * 100_000,
                                   "[a](f(" * 170_000]):
            self.make("s%d" % n, "---\nname: s%d\ndescription: d\n---\n%s\n" % (n, chunk))
            start = time.time()
            try:
                p = self.run_cli("--root", self.root, timeout=10)
            except subprocess.TimeoutExpired:
                self.fail("too slow on " + chunk[:12])
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertLess(time.time() - start, 10.0, chunk[:12])
            import shutil
            shutil.rmtree(os.path.join(self.root, "s%d" % n))

    def test_possible_pairs(self):
        for n in ("a", "b", "c"):
            self.make("skill-" + n, skill_md("skill-" + n, "Review pull requests for security vulnerabilities"))
        self.make("empty", "---\nname: empty\n---\n")
        s = self.audit("--max-pairs", "2")["summary"]
        self.assertEqual(s["overlap_pairs_possible"], 3)
        self.assertEqual(s["overlap_pairs_total"], 3)
        out = self.run_cli("--root", self.root, "--max-pairs", "2").stdout
        self.assertIn("3 of 3 possible pairs", out)
        self.assertIn("1 more pair(s) cut off", out)


def snapshot(top):
    h = hashlib.sha256()
    for dirpath, dirs, files in os.walk(top):
        dirs.sort()
        for n in sorted(dirs + files):
            p = os.path.join(dirpath, n)
            st = os.lstat(p)
            h.update(("%s|%o|%d|%d\n" % (os.path.relpath(p, top), st.st_mode, st.st_size, st.st_mtime_ns)).encode())
            if os.path.islink(p):
                h.update(os.readlink(p).encode())
            elif os.path.isfile(p):
                with open(p, "rb") as fh:
                    h.update(fh.read())
    return h.hexdigest()


if __name__ == "__main__":
    unittest.main()
