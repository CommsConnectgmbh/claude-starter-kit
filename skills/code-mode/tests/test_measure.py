import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "measure.py"
FIXTURES = HERE / "fixtures"


class MeasureTests(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), *map(str, args)],
            capture_output=True,
            text=True,
        )

    def result_event(self):
        return json.loads((FIXTURES / "code-chain-1.jsonl").read_text().splitlines()[-1])

    def test_missing_metrics_fail_and_are_excluded_from_medians(self):
        fields = (
            "usage", "usage.input_tokens", "usage.cache_creation_input_tokens",
            "usage.cache_read_input_tokens", "usage.output_tokens", "num_turns", "duration_ms",
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "code-chain-4.jsonl"
            for field in fields:
                with self.subTest(field=field):
                    event = self.result_event()
                    if field.startswith("usage."):
                        del event["usage"][field.split(".")[1]]
                    else:
                        del event[field]
                    path.write_text(json.dumps(event) + "\n", encoding="utf-8")
                    completed = self.cli("--json", FIXTURES / "code-chain-1.jsonl", path)
                    self.assertEqual(completed.returncode, 0, completed.stderr)
                    report = json.loads(completed.stdout)
                    run = report["runs"][1]
                    self.assertTrue(run["is_error"])
                    self.assertIn(f"missing result field: {field}", run["notes"])
                    variant = report["variants"][0]
                    self.assertEqual(variant["failed_runs"], 1)
                    self.assertEqual(variant["medians"]["input_tokens_total"], 1000)

    def test_non_finite_metrics_fail_and_json_remains_valid(self):
        fields = (
            "total_cost_usd", "num_turns", "duration_ms", "input_tokens",
            "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens",
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "non-finite.jsonl"
            for field in fields:
                for value in (float("nan"), float("inf"), float("-inf")):
                    with self.subTest(field=field, value=value):
                        event = self.result_event()
                        source = event if field in event else event["usage"]
                        source[field] = value
                        path.write_text(json.dumps(event) + "\n", encoding="utf-8")
                        completed = self.cli("--json", path)
                        self.assertEqual(completed.returncode, 0, completed.stderr)
                        report = json.loads(completed.stdout, parse_constant=self.fail)
                        run = report["runs"][0]
                        self.assertTrue(run["is_error"])
                        self.assertTrue(any(field in note for note in run["notes"]))
                        self.assertEqual(report["variants"][0]["failed_runs"], 1)

    def test_blank_lines_and_initial_bom_are_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "valid.jsonl"
            event = json.dumps(self.result_event())
            for text, encoding in (
                (f"\n \t\r\n{event}\n\n", "utf-8"),
                (f"{event}\n", "utf-8-sig"),
            ):
                with self.subTest(encoding=encoding):
                    path.write_bytes(text.encode(encoding))
                    completed = self.cli("--json", path)
                    self.assertEqual(completed.returncode, 0, completed.stderr)
                    run = json.loads(completed.stdout)["runs"][0]
                    self.assertFalse(run["is_error"])
                    self.assertEqual(run["notes"], [])

    def test_invalid_path_is_reported_even_with_valid_input(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.jsonl"
            completed = self.cli(FIXTURES, path)
        self.assertEqual(completed.returncode, 2)
        self.assertIn(str(path), completed.stderr)
        self.assertEqual(completed.stdout, "")

    def test_text_numbers_medians_and_factors(self):
        completed = self.cli(FIXTURES)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        lines = completed.stdout.splitlines()
        self.assertIn(
            "mcp-single-1.jsonl: error=false turns=3 input_total=2000 new_input=1500 "
            "output=40 cost_usd=0.0123 duration_s=1.5 tools=Read=1, demo.lookup=2",
            lines,
        )
        self.assertIn(
            "mcp-single: runs=3 failed=1 input_total=2500 output=50.5 "
            "cost_usd=0.0200 turns=3.5 duration_s=2.0",
            lines,
        )
        self.assertIn(
            "code-chain: runs=3 failed=2 input_total=1000 output=20 "
            "cost_usd=0.0080 turns=2 duration_s=1.0",
            lines,
        )
        self.assertIn("code-chain: 0.4000x", lines)
        self.assertIn("mcp-single: 1.0000x", lines)
        self.assertIn("mcp-single-3.jsonl: error=true", completed.stdout)
        self.assertIn("no result event", completed.stdout)
        self.assertIn("code-chain-3.jsonl: error=true", completed.stdout)
        self.assertIn("line 2: invalid JSON", completed.stdout)
        self.assertNotIn("Single result", completed.stdout)

    def test_json_report(self):
        completed = self.cli("--json", FIXTURES, FIXTURES / "mcp-single-1.jsonl")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        report = json.loads(completed.stdout)
        self.assertEqual(set(report), {"runs", "variants", "input_factors"})
        self.assertEqual(len(report["runs"]), 6)
        runs = {run["file"]: run for run in report["runs"]}
        self.assertEqual(
            runs["mcp-single-1.jsonl"],
            {
                "file": "mcp-single-1.jsonl",
                "variant": "mcp-single",
                "is_error": False,
                "turns": 3,
                "input_tokens_total": 2000,
                "new_input_tokens": 1500,
                "output_tokens": 40,
                "cost_usd": 0.01234,
                "duration_seconds": 1.54,
                "tool_calls": {"Read": 1, "demo.lookup": 2},
                "notes": [],
            },
        )
        self.assertTrue(runs["code-chain-2.jsonl"]["is_error"])
        self.assertTrue(runs["code-chain-3.jsonl"]["is_error"])
        self.assertTrue(runs["mcp-single-3.jsonl"]["is_error"])
        self.assertIsNone(runs["mcp-single-3.jsonl"]["input_tokens_total"])

        variants = {entry["variant"]: entry for entry in report["variants"]}
        self.assertEqual(variants["mcp-single"]["medians"], {
            "input_tokens_total": 2500,
            "output_tokens": 50.5,
            "cost_usd": 0.02,
            "turns": 3.5,
            "duration_seconds": 2.0,
        })
        self.assertEqual(variants["code-chain"]["failed_runs"], 2)
        self.assertEqual(report["input_factors"], [
            {"variant": "code-chain", "factor": 0.4},
            {"variant": "mcp-single", "factor": 1.0},
        ])

    def test_show_result_truncates_to_1500_characters(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "long-result-1.jsonl"
            event = json.loads((FIXTURES / "code-chain-1.jsonl").read_text().splitlines()[-1])
            event["result"] = "é" * 1500 + "end marker"
            path.write_text(json.dumps(event) + "\n", encoding="utf-8")
            completed = self.cli(path, "--show-result", "--json")
            self.assertEqual(completed.returncode, 0, completed.stderr)
            report = json.loads(completed.stdout)
            self.assertEqual(report["runs"][0]["result"], "é" * 1500)
            self.assertEqual(report["input_factors"], [])
            completed = self.cli(path, "--show-result")
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("  Result: " + "é" * 1500, completed.stdout.splitlines())
            self.assertNotIn("end marker", completed.stdout)

    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            completed = self.cli(directory, "--json")
        self.assertEqual(completed.returncode, 2)
        self.assertIn("No run files found", completed.stderr)
        self.assertEqual(completed.stdout, "")


if __name__ == "__main__":
    unittest.main()
