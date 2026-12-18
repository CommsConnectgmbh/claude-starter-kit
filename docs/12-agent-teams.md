# Agent teams: when more agents help, and when they just cost more

[Deutsch](12-agent-teams.de.md) · **English**

Running several agents at once is easy. Getting a better or faster result from it takes a few rules. This guide combines Anthropic's published measurements with what we found when we measured a month of our own sessions.

## What Anthropic measured

From [Evidence from scaling agents at Anthropic](https://www.anthropic.com/institute/scaling-agents) (December 15, 2026):

- People usually talk to **one agent that coordinates a team**.
- The median employee on a research team had a **daily peak of about 10 agents** working at once in October 2026. That is a peak, not ten agents running around the clock.
- **Larger teams are mainly faster.** Given enough time, smaller teams can eventually match them. In one test, four times the agents did the work about twice as fast.
- **A better model can beat a bigger team.** On one task, a single Opus 5.5 agent made a training step about 1.9 times faster. Four Opus 5 agents reached about 1.4 times.
- About **a third of output tokens went to checking** their own and each other's work.
- **Teams can drown in their own process.** One team asked another agent for permission 61,435 times in a single day.

The report describes Anthropic's workloads and budgets. It is not a setup guide, and its team sizes don't transfer to a subscription with usage limits.

## What we found in our own sessions

One setup, one month, measured from local session metadata and valued at API list prices. Your numbers will differ.

- **Context size was the main cost.** Reading cached context made up 49% of the value, output only 18%.
- **A few long-lived subagents dominated.** Fewer than 5% of subagents made more than 200 model calls each, and they accounted for 62% of all subagent cost.
- **Our rule had a gap.** "Start fresh at 200k tokens" was added during the month and did not mention subagents. We have not measured its effect.

## The rules

The numbers below are starting values we chose. Adjust them after measuring.

1. **Talk to one coordinator.** It splits the work, hands it out, merges the results and reports once.
2. **Use a team only for work that splits.** With three or more independent parts, start with 3 to 5 agents. Keep tightly coupled work, small jobs and follow-up questions with one agent.
3. **Write a complete brief.** Goal, location, files the agent owns, limits, acceptance check and the expected form of the answer. Give every agent that writes code its own git worktree.
4. **One assignment per agent, then stop.** Near 200 model calls or 200k tokens of context, save the state, the evidence and the next step, and let a fresh agent continue.
5. **Choose the model on purpose.** Use a mid-tier model for routine subtasks and a stronger one for planning, hard problems and acceptance. Try a stronger model before adding agents.
6. **Share one task list.** Task, owner, status, evidence. No status rounds between agents and no approval steps the agents invented themselves.
7. **Review in one batch.** An independent reviewer returns all findings at once, then checks the fixes. If the same change is blocked twice, stop resubmitting and rethink its scope.

## Avoid endless review rounds

We classified 386 blocking review findings from our own release process. A single AI reviewer did the sorting, so treat the shares as approximate. About 62% named a concrete bug or a gap in data, auth or payment handling, 19% were about tests that didn't fit the change, and 19% were about process, paperwork or general robustness. The reviewers were mostly right. Many of the repeated rounds came from how changes were resubmitted.

**Before you submit again:**

- Fix the whole class of bug. List every state and call site that behaves the same way, then test them together.
- Simplify before you add safeguards. Automate the clear standard case and send everything else to manual review.
- Update to the current main branch, then run the tests. Don't submit with a red or pending check.
- Make test doubles behave like the real service in every way that matters to the change, including triggers and error responses.

**Tell the reviewer what may block:** a concrete bug, a gap in data, auth, payment or an irreversible step, or a test that doesn't prove the change. Red or pending required checks still block. Everything else is a note. Don't require an exact file and line before a finding may block. Almost none of our findings gave one, including the serious ones we confirmed in the code.

## Which work splits well?

| Splits well | Keep with one agent |
|---|---|
| Looking for one kind of bug across separate modules | Debugging one failure with an unknown cause |
| Running test suites for several apps | A refactor where every file depends on the others |
| Researching independent questions | Writing one coherent document |
| The same small change in several repos | Anything you can describe in one sentence |

## A brief you can copy

```text
Goal: <one verifiable result>
Location: <repo, worktree, branch>
You own: <files or folders nobody else edits>
Do not touch: <files, services, other sessions>
Data: <public / internal / must stay local>
Done when: <command and expected result>
Report back: result, evidence, open points. At most 15 lines.
Stop after this assignment. If you run long, save your state and the next step first.
```

## Set a default model for subagents

Without a default, subagents can inherit the model of your main session. This variable is the fallback when neither the individual call nor the agent definition names a model. In `~/.claude/settings.json`:

```json
{
  "env": {
    "CLAUDE_CODE_SUBAGENT_MODEL": "sonnet"
  }
}
```

Name a stronger model explicitly in the assignments that need it. Built-in agents can behave differently, so check the [subagent documentation](https://code.claude.com/docs/en/sub-agents).

## Measure before you add more agents

Compare the same kind of task with one agent and with a small team. Record the elapsed time, the tokens, the number of review rounds and whether the result passed its check the first time. Keep the team only if it wins on something you care about.

Session files can contain customer data, personal data and credentials. Analyze them locally, and extract only metadata such as model, token counts and timestamps.
