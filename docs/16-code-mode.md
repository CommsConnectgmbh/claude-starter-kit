# Code Mode in Claude Code

Code Mode is Cloudflare's name for an approach built for MCP. In a sequence of
ordinary tool calls, every intermediate result passes through the model. In
Code Mode, Claude writes a short program that calls the tools, uses their
results in code, and returns only the final result. [Cloudflare's Code Mode introduction](https://blog.cloudflare.com/code-mode/)

## When it helps

Claude Code's MCP tool search loads tool definitions on demand and is on by
default where supported. `ENABLE_TOOL_SEARCH=false` turns it off. This already
handles most of the cost of loading many tool definitions. Repeated round trips
and large tool results can still add up. [Claude Code MCP guide](https://code.claude.com/docs/en/mcp)

Try Code Mode for three or more dependent calls, loops over lists, or large
page snapshots, list responses, and logs when you only need a filtered or
aggregated answer. Use the direct tool for a single call.

## How to use it

Invoke `/code-mode` and describe the read-only task and the fields you want back.
There are two ways Claude can run it.

- If your MCP server provides a code tool, Claude can use it and return only the
  fields you asked for. Playwright MCP exposes `browser_run_code_unsafe` in
  current versions. [Playwright MCP guide](https://playwright.dev/docs/getting-started-mcp)
- Otherwise, Claude can write one Node, Python, or shell script against the
  service's CLI, SDK, or API and run it through Bash. The script prints only
  the result.

Keep actions that change or send something, or require approval, in separate
visible tool calls. That includes sending, deleting, paying, deploying, and
publishing. Permission prompts and hooks can inspect each visible call. They
cannot inspect each operation hidden inside a script as a separate tool call.

A Bash script runs with your shell rights. Read the current script, then
approve the specific command, such as `node check.js`, once for that run.
Do not save a permanent rule for a script whose contents can change. Prompts
and hooks see `node check.js`, and a saved rule keeps allowing it even after
Claude rewrites the file. Review snippets sent to an MCP code tool as well.
Anything the script prints still reaches the model.

## Programmatic tool calling on the Claude API

The Claude API calls this approach *programmatic tool calling*. Add
`code_execution_20260120` or later and set
`"allowed_callers": ["code_execution_20260120"]` on your custom tools for
that code execution version. Anthropic reports that adding programmatic tool
calling to basic search tools improved performance by an average of 11 percent
while using 24 percent fewer input tokens on BrowseComp and DeepSearchQA.
[Claude API programmatic tool calling docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling)

Programmatic tool calling supports custom tools without `strict: true`.
Tools provided by the API's MCP connector are unavailable for programmatic
calls. You cannot force programmatic calling of a specific tool via
`tool_choice`, and `disable_parallel_tool_use: true` is unsupported.
Enforce access in your tool implementation because `allowed_callers` is not a
security boundary. Code runs in Anthropic's code execution containers. The
feature is ineligible for zero data retention, and data is retained for up to
30 days. [Claude API limits and data retention](https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling)

## Case study

Measured on 21 December 2026 with Claude Code 2.1.322 in headless mode
(`claude -p --output-format stream-json --verbose`) and the `sonnet` model
alias. Only project settings were loaded (`--setting-sources project`).
`--strict-mcp-config` restricted each run to the Playwright MCP server or to
no MCP servers. Each variant used the same task text across three runs.

The task was to open a small company website, collect the internal links in
the main navigation (at most 6), visit each page, and return a table with URL,
HTTP status, page title, and first H1.

| Variant | Turns | Input tokens | Cost (USD) |
|---|---|---|---|
| MCP single steps | 15, 18, 19 | 260558, 259781, 269135 | 0.1538, 0.1505, 0.1385 |
| MCP with its code tool | 4, 5, 4 | 63822, 81016, 63790 | 0.0246, 0.0346, 0.0244 |
| One script via Bash | 3 each | 31473, 31585, 31432 | 0.0379, 0.0384, 0.0231 |

- **MCP single steps.** Playwright MCP ran with `browser_evaluate` and
  `browser_run_code_unsafe` disabled. All three answers were wrong. Every
  run skipped navigation pages, two runs listed the home page instead, and
  one run returned only 4 rows.
- **MCP with its code tool.** All Playwright tools were available. Claude
  chose `browser_run_code_unsafe` on its own and answered correctly in all
  three runs.
- **One script via Bash.** With no MCP server, Claude wrote and ran one Node
  Playwright script. All three answers were correct.

The expected answer was checked independently by reading the navigation links
with Playwright.

### Medians from `scripts/measure.py`

| Variant | Input tokens | Cost (USD) | Turns |
|---|---:|---:|---:|
| MCP single steps | 260558 | 0.1505 | 18 |
| MCP with its code tool | 63822 | 0.0246 | 4 |
| One script via Bash | 31473 | 0.0379 | 3 |

The Bash script used the fewest input tokens. The MCP code tool cost less in
two of the three runs because writing the Bash script incurred output and
cache-write tokens.

This case study covers one website, one task, one model, and three runs per
variant. Other tasks will produce different numbers.

## Repeat the comparison

Measure on your own task before adopting Code Mode. Use the same prompt and
model for each variant, and verify the answers independently before comparing
tokens, cost, and turns. [Token efficiency guide](10-token-efficiency.md)

Record each run with `claude -p --output-format stream-json --verbose` and
save stdout as `<variant>-<n>.jsonl`. Use `--mcp-config` with
`--strict-mcp-config` to control which servers load and `--allowedTools` or
`--disallowedTools` to control which tools Claude can use. Use
`--setting-sources project` to load only project settings and
`--no-session-persistence` to keep these runs out of saved sessions.

From the `skills/code-mode` directory, run the [measurement script](../skills/code-mode/scripts/measure.py).

```bash
python3 scripts/measure.py <folder>
```

The default report shows per-run metrics, tool counts, and variant medians
that exclude errored runs. Total input includes cache writes and reads.
`--json` emits the report as JSON. `--show-result` includes a preview of the
final answer. The script reports execution errors from the logs and leaves
answer correctness for you to check.
