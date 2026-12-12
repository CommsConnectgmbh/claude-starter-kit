import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest

LAUNCHER = Path(__file__).resolve().parents[1] / "tools/gemini-research"


class GeminiResearchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.logs = self.root / "state"
        self.data = self.root / "public"
        self.data.mkdir()
        fake = self.root / "agy"
        fake.write_text(f"""#!{sys.executable}
import pathlib, sys
args = sys.argv[1:]
print(args[args.index("--model") + 1])
print(",".join(sorted(p.name for p in pathlib.Path.cwd().iterdir())))
if "withhold me" in args[args.index("--print") + 1]:
    print("case-holder" + chr(64) + "mail.invalid")
""", encoding="utf-8")
        fake.chmod(0o700)
        self.env = {"PATH": os.defpath, "GEMINI_CLI_BIN": str(fake), "RESEARCH_VAULT": str(self.logs)}

    def run_research(self, *args):
        return subprocess.run([sys.executable, str(LAUNCHER), *args], env=self.env,
                              capture_output=True, text=True)

    def test_selects_models_and_copies_public_text_only(self):
        (self.data / "public.txt").write_text("Public sample\n", encoding="utf-8")
        (self.data / ".env").write_text("Sensitive filename\n", encoding="utf-8")
        (self.data / "identifier.txt").write_text("case-holder" + chr(64) + "mail.invalid",
                                                   encoding="utf-8")
        (self.data / "binary").write_bytes(b"\x00\xff")
        (self.data / "outside").symlink_to(self.root)
        for args, model in (((), "gemini-4-hydrogen-high"),
                            (("-m", "gemini-4-neon-high"), "gemini-4-neon-high")):
            with self.subTest(model=model):
                result = self.run_research("-C", str(self.data), *args, "Look up public releases")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines(), [model, "public.txt"])

    def test_refuses_sensitive_prompt_and_withholds_sensitive_output(self):
        result = self.run_research("API_KEY=" + "a1b2c3d4" * 3)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse(self.logs.exists())
        result = self.run_research("withhold me")
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertEqual(result.stdout, "")
        log, = (self.logs / "withheld").glob("*.log")
        self.assertEqual(stat.S_IMODE(log.stat().st_mode), 0o600)
        self.assertIn("case-holder", log.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
