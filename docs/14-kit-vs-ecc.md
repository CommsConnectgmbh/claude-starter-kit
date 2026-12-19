# This kit next to ECC

[ECC](https://github.com/affaan-m/ecc) is one of the most starred Claude Code setups on GitHub, with more than 300,000 stars (324,613 on 18 December 2026). We put it next to this kit, compared the parts and took over what was better. This page shows the result, including the points where ECC is ahead.

Compared: ECC at commit [`c5e112a`](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db) and this kit, on 18 December 2026. We made this kit, so read our verdicts with that in mind and check the sources.

## Size

| | ECC, full repository | Kit, core | Kit, core and all packs |
|---|---|---|---|
| Skills | 329 | 21 | 218 |
| Agents | 72 | 16 | 16 |
| Slash commands | 99 | 0 (skills are called directly) | 0 |
| Registered hook commands | 30 | 1 | 1 |
| Length of all skill descriptions | 101,436 characters | 8,316 characters | 76,636 characters |
| Length of all `SKILL.md` files | 433,091 words | 12,379 words | 370,028 words |
| Skill pairs with similar descriptions | 204 of 53,956 possible | 2 of 210 possible | 168 of 23,653 possible |

The kit's 16th agent, `skill-finder`, was added on 19 December 2026. The last three rows come from this kit's own [`skill_audit.py`](../skills/skill-audit/scripts/skill_audit.py) with default settings. Nobody should install everything, here or there. ECC has smaller profiles, this kit has packs. Measured by share, ECC has fewer similar pairs than our full set, because our packs go deep into single topics such as Expo or sales.

## The difference in approach

ECC is one large collection and covers many languages and coding tools. This kit writes a small core itself and picks the rest: we searched 28 open-source collections, ECC included, shortlisted 408 skills, kept 197 and had every kept one read in full. The [skill packs page](15-skill-packs.md) lists them with source, license and what to know before installing. 26 of them come from ECC, because they were the best we found for their topic.

## Part by part

| Part | Ahead in our view | Why |
|---|---|---|
| Breadth by topic | Depends | ECC covers more programming languages. The packs here cover more of marketing, sales, mobile apps, motion design and Cloudflare |
| Origin and safety of skills | Kit | Every pack skill has a fixed commit, a checksum, a license and, where we found something to know, a note. Changed copies are never overwritten without a backup |
| Review agents | Even | See the test below |
| Number of agents | ECC | Many of its 72 agents are the same role for another language. We wrote one per role that adapts to the project |
| Protective hooks | ECC for range, kit for simplicity | ECC registers 30 hook commands. [`kit-guard`](13-guardrails-and-review.md) has five rules, and two more checks are optional |
| Testing and verification | Kit | Same core idea in far less text: [`tdd`](../skills/tdd/SKILL.md) has 203 words, ECC's `tdd-workflow` 3,324 |
| Founder topics | Kit | Demand check before building, contracts, sales, pricing, German legal and tax agents |
| Support for other coding tools | ECC | Installers for Codex, Cursor, Gemini CLI, OpenCode and others. This kit is for Claude Code |
| Community | ECC | More users, more contributors, more releases |

## Review agents in a blind test

We let `code-reviewer`, `security-reviewer` and `database-reviewer` from both sides review the same nine small repositories, twice each. The cases were written and locked before anyone opened the agent files. Model for both: Claude Sonnet 5.5.

| | Kit | ECC | No agent |
|---|---|---|---|
| Planted defects found | 24 of 24 | 24 of 24 | 23 of 24 |
| False alarms | 2 | 7 | 4 |
| Clean changes passed without a false alarm | 5 of 6 | 4 of 6 | 4 of 6 |
| Average length of the answer | 1,814 tokens | 1,351 tokens | 1,195 tokens |

**No agent text clearly improved the review.** In the third column the model got the same task without any agent text and did almost as well. Those runs came about an hour later, and the scorer knew which side they were. The kit raised the fewest false alarms, which can be chance in a test this small: nine cases, two runs each. The cases were too easy to show a difference, and Claude models wrote and scored them.

What an agent gives you for certain is a context of its own: the reviewer does not know the arguments of the session that wrote the code, and the files it reads do not fill your window. Do not expect a longer agent file to find more.

## What we took from ECC

- The proof rules of its code reviewer: line, trigger and missing safeguard, and an empty report is a good answer
- The idea of hooks and deny rules as a protection outside the model
- "Search before you build" and delegation with evidence, as short rules in [`CLAUDE.global.example.md`](../templates/CLAUDE.global.example.md)
- Independent critical voices in [`council`](../skills/council/SKILL.md) for decisions that are hard to undo
- Protection for uncommitted work, a secret check at commit and a project check before "done", each rebuilt smaller:
  - ECC stops a destructive git command once and lets the repeated command through. [`kit-guard`](../hooks/kit-guard.py) looks whether something would be lost and stops only then.
  - ECC's Claude Code hook checks for keys before the whole command runs, so `git add . && git commit` passes. Ours is a [git hook](../templates/git-hooks/pre-commit) and sees what is committed. ECC has such a git hook too, for its Codex setup.
  - ECC's check at the end covers TypeScript and reports errors in edited files. [`stop-check`](../hooks/stop-check.py) runs the command you choose for the whole project.

## What we left out on purpose

- **Fixed numbers** such as 80 % test coverage or 800 lines per file. They are easy to satisfy without making the code better.
- **The session observer.** ECC can learn from your work by storing tool inputs and outputs in local files. It redacts known secret patterns. Customer data and other confidential text do not follow a pattern. In ECC it belongs to the standard hook profile. You can install ECC without hooks, and the background analysis is off until you enable it.
- **Questions before the first edit of a file.** ECC tested its own version openly and well: 25 of 48 tasks passed with it, 18 of 48 without, which its authors call not confirmed, at about 40 % more cost.
- **Agents that must always run.** You decide when a change is worth a review. The same goes for our [skill finder](16-skill-finder.md): it stays off until you switch it on.

## Which one should you take?

- **This kit** if you use Claude Code, want a core you can read completely and add only the topics you need.
- **ECC** if you work with several coding tools or in a language we do not cover.
- **Both** works too. Some names exist in both, for example `council` and `code-reviewer`. This installer saves your version before replacing it. Run `/skill-audit` afterwards.
