#!/usr/bin/env python3
"""Compare Claude Code runs recorded with --output-format stream-json."""

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re
from statistics import median
import sys


METRICS = (
    "input_tokens_total", "output_tokens", "cost_usd", "turns", "duration_seconds",
)
USAGE_FIELDS = (
    "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens",
)


def collect_files(paths, parser):
    files = {}
    for path in paths:
        if path.is_dir():
            candidates = sorted(path.glob("*.jsonl"))
        elif path.is_file():
            candidates = [path]
        else:
            parser.error(f"not a file or directory: {path}")
        for candidate in candidates:
            if candidate.is_file():
                files.setdefault(candidate.resolve(), candidate)
    return files.values()


def read_metrics(result, notes):
    fields = [
        (result, "num_turns", "", (int,)),
        (result, "total_cost_usd", "", (int, float)),
        (result, "duration_ms", "", (int, float)),
    ]
    usage = result.get("usage")
    if "usage" not in result:
        notes.append("missing result field: usage")
    elif not isinstance(usage, dict):
        notes.append("invalid result field: usage")
    else:
        fields.extend((usage, key, "usage.", (int,)) for key in USAGE_FIELDS)

    metrics = {}
    for source, key, prefix, types in fields:
        if key not in source:
            notes.append(f"missing result field: {prefix}{key}")
            continue
        value = source[key]
        if type(value) not in types or (type(value) is float and not math.isfinite(value)):
            notes.append(f"invalid result field: {prefix}{key}")
            continue
        metrics[key] = value
    if not isinstance(usage, dict) or len(metrics) != len(fields):
        return {}

    try:
        duration_seconds = metrics["duration_ms"] / 1000
    except OverflowError:
        notes.append("invalid result field: duration_ms")
        return {}

    new_input = metrics["input_tokens"] + metrics["cache_creation_input_tokens"]
    return {
        "turns": metrics["num_turns"],
        "input_tokens_total": new_input + metrics["cache_read_input_tokens"],
        "new_input_tokens": new_input,
        "output_tokens": metrics["output_tokens"],
        "cost_usd": metrics["total_cost_usd"],
        "duration_seconds": duration_seconds,
    }


def read_run(path, show_result):
    notes = []
    tool_calls = Counter()
    result = None
    try:
        with path.open("rb") as stream:
            for number, line in enumerate(stream, 1):
                try:
                    decoded = line.decode("utf-8-sig" if number == 1 else "utf-8")
                    if not decoded.strip():
                        continue
                    event = json.loads(decoded)
                except (ValueError, RecursionError):
                    notes.append(f"line {number}: invalid JSON")
                    continue
                if not isinstance(event, dict):
                    notes.append(f"line {number}: expected a JSON object")
                    continue
                if event.get("type") == "result":
                    result = event
                elif event.get("type") == "assistant":
                    message = event.get("message")
                    blocks = message.get("content") if isinstance(message, dict) else None
                    if not isinstance(blocks, list):
                        continue
                    for block in blocks:
                        if isinstance(block, dict) and block.get("type") == "tool_use":
                            name = block.get("name")
                            if isinstance(name, str):
                                name = re.sub(r"^mcp__(.+?)__(?=.)", r"\1.", name)
                                tool_calls[name] += 1
    except OSError as exc:
        notes.append(f"cannot read file ({exc.strerror})")

    run = dict.fromkeys((*METRICS, "new_input_tokens"))
    if result is None:
        notes.append("no result event")
    else:
        run.update(read_metrics(result, notes))
        if show_result and isinstance(result.get("result"), str):
            run["result"] = result["result"][:1500]

    return {
        "file": path.name,
        "variant": re.sub(r"-[0-9]+$", "", path.stem),
        "is_error": bool(notes or (result and result.get("is_error"))),
        **run,
        "tool_calls": dict(sorted(tool_calls.items())),
        "notes": notes,
    }


def summarize(runs):
    groups = defaultdict(list)
    for run in runs:
        groups[run["variant"]].append(run)

    variants = []
    for name, group in sorted(groups.items()):
        successful = [run for run in group if not run["is_error"]]
        variants.append({
            "variant": name,
            "runs": len(group),
            "failed_runs": len(group) - len(successful),
            "medians": {
                key: median(run[key] for run in successful) if successful else None
                for key in METRICS
            },
        })

    factors = []
    if len(variants) >= 2:
        inputs = [variant["medians"]["input_tokens_total"] for variant in variants]
        highest = max((value for value in inputs if value is not None), default=None)
        for variant, value in zip(variants, inputs):
            factor = None
            if value is not None:
                factor = value / highest if highest else 1.0
            factors.append({"variant": variant["variant"], "factor": factor})
    return {"runs": runs, "variants": variants, "input_factors": factors}


def format_value(value, decimals=None):
    if value is None:
        return "n/a"
    if decimals is not None:
        return f"{value:.{decimals}f}" if isinstance(value, (int, float)) else "n/a"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def print_text(report):
    for run in report["runs"]:
        tools = ", ".join(f"{name}={count}" for name, count in run["tool_calls"].items())
        notes = f" ({'; '.join(run['notes'])})" if run["notes"] else ""
        print(
            f"{run['file']}: error={str(run['is_error']).lower()} "
            f"turns={format_value(run['turns'])} "
            f"input_total={format_value(run['input_tokens_total'])} "
            f"new_input={format_value(run['new_input_tokens'])} "
            f"output={format_value(run['output_tokens'])} "
            f"cost_usd={format_value(run['cost_usd'], 4)} "
            f"duration_s={format_value(run['duration_seconds'], 1)} "
            f"tools={tools or '-'}{notes}"
        )
        if "result" in run:
            print(f"  Result: {run['result']}")

    print("\nVariant medians (successful runs)")
    for variant in report["variants"]:
        values = variant["medians"]
        print(
            f"{variant['variant']}: runs={variant['runs']} failed={variant['failed_runs']} "
            f"input_total={format_value(values['input_tokens_total'])} "
            f"output={format_value(values['output_tokens'])} "
            f"cost_usd={format_value(values['cost_usd'], 4)} "
            f"turns={format_value(values['turns'])} "
            f"duration_s={format_value(values['duration_seconds'], 1)}"
        )

    if report["input_factors"]:
        print("\nMedian input factors (relative to the highest median)")
        for item in report["input_factors"]:
            factor = item["factor"]
            print(f"{item['variant']}: {f'{factor:.4f}x' if factor is not None else 'n/a'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path, help="files or directories of *.jsonl")
    parser.add_argument("--json", action="store_true", help="print a single JSON document")
    parser.add_argument("--show-result", action="store_true", help="include up to 1500 result characters")
    args = parser.parse_args()
    runs = [read_run(path, args.show_result) for path in collect_files(args.paths, parser)]
    if not runs:
        parser.exit(2, "No run files found.\n")
    report = summarize(runs)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_text(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
