---
name: code-mode
description: >-
  Bundle read-only tool work into code for three or more dependent calls, loops
  over lists, or large intermediate results that only need filtering or
  aggregation. Skip for a single call, state changes, or actions requiring approval.
user-invocable: true
---

# Code Mode

Write a short program that calls the tools, processes intermediate results in
code, and returns only the final result Claude needs.

## Run a read-only workflow

- Use the MCP server's own code tool when available, such as Playwright's
  `browser_run_code_unsafe`.
- Otherwise write one short Node, Python, or shell script that uses the
  available CLI, SDK, or API. Run it through Bash.
- Keep loops, filtering, and aggregation in the program. Return the requested
  fields and surface failed or missing items. For example, return a table of
  page titles and statuses without printing the page snapshots.

Use the direct tool for a single call. Send, delete, pay, deploy, publish, and
other actions that change state or need approval each belong in a separate,
visible tool call so permission prompts and hooks can see them. Calls inside a
script are hidden from those checks.

## Review before running

A Bash script runs with the user's shell rights. Show the current script for
review and ask the user to approve the specific command, such as
`node check.js`, once for that run after reading the script. Do not save a
permanent rule for a script whose contents can change. Prompts and hooks see
`node check.js`, and a saved rule keeps allowing it even after Claude rewrites
the file. Review code sent to an MCP code tool before authorizing it, too.
Anything the script prints still reaches the model. Leave credentials and
unneeded sensitive data out of its output.

## Measure on your task

Compare direct calls with Code Mode on the same task and model before adopting
it. Capture each headless run with
`claude -p --output-format stream-json --verbose` and save its stdout as
`<variant>-<n>.jsonl`. From the skill directory, run the bundled
[measurement script](scripts/measure.py).

```bash
python3 scripts/measure.py <folder>
```

The script accepts files or directories of JSONL runs and groups them by
filename after stripping the trailing run number. Each run shows error status,
turns, total input tokens, new input tokens, output tokens, USD cost, duration
in seconds, and tool counts. Total input includes ordinary input, cache writes,
and cache reads. New input includes ordinary input and cache writes.

The report gives variant medians for total input, output, cost, turns, and
duration, excluding errored runs. With multiple variants, it also compares
median total input with the highest median. Use `--json` for machine-readable
output and `--show-result` to include up to 1500 characters of the final result.
Leave result text out when sharing reports that may contain sensitive data.
Check the answers independently. A completed run can still give a wrong answer.
