"""Agent files: a typo in the header could silently remove a tool limit."""
import os
import re
import tempfile
import unicodedata
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = {"Read", "Write", "Edit", "NotebookEdit", "Bash", "Grep", "Glob", "WebFetch", "WebSearch", "TodoWrite", "Skill"}
KEYS = {"name", "description", "tools", "disallowedTools", "model"}
PERSONAL = re.compile(r"/Users/(?!you\b|<)\w|/home/(?!you\b|user\b|<)\w|[A-Z]:\\Users\\")


def problems(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    head = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not head:
        return ["no header"]
    out, data = [], {}
    for line in head.group(1).splitlines():
        key, colon, value = line.partition(": ")
        if not colon or key not in KEYS or key in data:
            out.append("unexpected header line: %s" % line[:60])
        data[key] = value.strip()
    if data.get("name") != os.path.basename(path)[:-3]:
        out.append("name differs from the file name")
    if len(data.get("description", "")) < 40:
        out.append("description missing or too short")
    if not data.get("tools") and not data.get("disallowedTools"):
        out.append("no tool limit")
    for key in ("tools", "disallowedTools"):
        for tool in filter(None, (t.strip() for t in data.get(key, "").split(","))):
            if tool not in TOOLS:
                out.append("unknown tool: %s" % tool)
    if PERSONAL.search(text):
        out.append("personal path")
    if any(unicodedata.category(c) == "Cf" for c in text.replace("\u200d", "").replace("\ufeff", "\u200b")):
        out.append("invisible character")
    return out


class Agents(unittest.TestCase):
    def test_all_agents(self):
        folder = os.path.join(ROOT, "agents")
        names = [n for n in os.listdir(folder) if n.endswith(".md")]
        self.assertGreater(len(names), 10)
        for name in names:
            with self.subTest(name):
                self.assertEqual(problems(os.path.join(folder, name)), [])

    def test_each_rule_can_fail(self):
        good = "---\nname: demo\ndescription: %s\ntools: Read, Grep\n---\nText\n" % ("words " * 10)
        cases = {
            "": good, "no header": "Text\n", "name differs": good.replace("name: demo", "name: other"),
            "description missing": good.replace("words " * 10, "short"),
            "unknown tool": good.replace("Grep", "Gerp"), "no tool limit": good.replace("tools: Read, Grep\n", ""),
            "unexpected header line": good.replace("tools:", "tool:"),
            "personal path": good + "/Users/jane/x\n", "invisible character": good + "a\u202eb\n",
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "demo.md")
            for expected, text in cases.items():
                with self.subTest(expected or "good"):
                    with open(path, "w", encoding="utf-8") as fh:
                        fh.write(text)
                    found = problems(path)
                    self.assertEqual(bool(found), bool(expected), found)
                    self.assertTrue(any(expected in f for f in found) or not expected, found)


if __name__ == "__main__":
    unittest.main()
