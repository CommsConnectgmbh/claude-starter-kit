"""The published lists must match the catalogue and the folders."""
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


class Docs(unittest.TestCase):
    def setUp(self):
        self.cat = json.loads(read("catalog", "catalog.json"))

    def test_pack_page_lists_every_skill_at_its_pinned_commit(self):
        page = read("docs", "15-skill-packs.md")
        for s in self.cat["skills"]:
            src = self.cat["sources"][s["source"]]
            row = [line for line in page.splitlines() if line.startswith("| `%s` |" % s["name"])]
            self.assertEqual(len(row), 1, s["name"])
            self.assertIn("%s/tree/%s/%s)" % (src["url"], src["commit"], s["path"]), row[0])
            self.assertIn(s["summary"], row[0])
            self.assertIn(s["note"], row[0])

    def test_readmes_show_the_right_pack_sizes(self):
        for name in ("README.md", "README.de.md"):
            text = read(name)
            for pack in self.cat["packs"]:
                size = sum(s["pack"] == pack for s in self.cat["skills"])
                self.assertIn("| `%s` | %d |" % (pack, size), text, name)

    def test_installer_and_readmes_know_every_skill_and_agent(self):
        installer = read("install.sh")
        for folder, names in (("skills", os.listdir(os.path.join(ROOT, "skills"))),
                              ("agents", [f[:-3] for f in os.listdir(os.path.join(ROOT, "agents")) if f.endswith(".md")])):
            for name in names:
                if name.startswith("."):
                    continue
                self.assertRegex(installer, r"(^|\s)%s([\s;]|$)" % re.escape(name), folder)
                for readme in ("README.md", "README.de.md"):
                    self.assertRegex(read(readme), r"[\[`/]%s[\]`.]" % re.escape(name), readme)

    def test_pack_skills_do_not_collide_with_the_core(self):
        core = set(os.listdir(os.path.join(ROOT, "skills")))
        self.assertEqual(core & {s["name"] for s in self.cat["skills"]}, set())

    def test_links_to_a_heading_find_it(self):
        pages = ["README.md", "README.de.md"] + [
            "docs/" + f for f in os.listdir(os.path.join(ROOT, "docs")) if f.endswith(".md")]
        checked = 0
        for page in pages:
            for target, anchor in re.findall(r"\]\(([^)#\s:]*\.md)?#([^)\s]+)\)", read(page)):
                path = os.path.normpath(os.path.join(os.path.dirname(page), target)) if target else page
                titles = re.findall(r"^#+ (.+)$", read(path), re.M)
                slugs = [re.sub(r"[^\w\- ]", "", t.lower()).replace(" ", "-") for t in titles]
                self.assertIn(anchor, slugs, "%s links to %s" % (page, path))
                checked += 1
        self.assertGreater(checked, 0)


if __name__ == "__main__":
    unittest.main()
