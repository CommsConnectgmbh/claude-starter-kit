# This kit next to ECC

[ECC](https://github.com/affaan-m/ecc) is one of the most starred Claude Code setups on GitHub, with more than 300,000 stars (324,613 on 18 December 2026). We put it next to this kit, compared the parts and took over what was better. This page shows the result, including the points where ECC is ahead.

Compared: ECC at commit [`c5e112a`](https://github.com/affaan-m/ecc/tree/c5e112a54968f9e3dab7f31034306585a39cf1db) and this kit, on 18 December 2026. We read the ECC files and did not run its code. We made this kit, so read our verdicts with that in mind and check the sources.

## Size

| | ECC, full repository | This kit, core |
|---|---|---|
| Skills | 329 | 17 |
| Agents | 72 | 3 |
| Slash commands | 99 | 0 (skills are called directly) |
| Registered hook commands | 30 | 1 |
| Length of all skill descriptions | 101,436 characters | 6,921 characters |
| Length of all `SKILL.md` files | 433,091 words | 10,710 words |
| Skill pairs with similar descriptions | 204 of 53,956 possible | 0 of 136 possible |

The last three rows come from this kit's own [`skill_audit.py`](../skills/skill-audit/scripts/skill_audit.py) with default settings. A similar description is a hint and does not prove duplicate work, and the share is small in both collections. ECC does not expect you to install everything: it has smaller profiles and an option without hooks. The numbers describe what you choose from.

## Part by part

| Part | Better in our view | Why | What we did |
|---|---|---|---|
| Code review agent | ECC | The kit had none. ECC demands proof for severe findings and accepts an empty report | Added [`code-reviewer`](../agents/code-reviewer.md), shortened, with the evidence rules |
| Protective hooks | ECC | The kit had none in the core | Took the idea and wrote a small hook with four rules: [`kit-guard`](12-guardrails-and-review.md) |
| Deny rules for secrets | ECC | Its security guide starts there, our template had none | Added to [`settings.example.json`](../settings.example.json) |
| Search before building | ECC | Our guides did not mention it | One rule in [`CLAUDE.global.example.md`](../templates/CLAUDE.global.example.md) instead of a whole skill |
| Delegation and saving state before compaction | ECC | Clearer about evidence from subagents and about what is lost | Short rules in the same template |
| Looking after installed skills | Both | ECC has several skills for it, mostly based on judgment. We wanted numbers first | Wrote [`skill-audit`](../skills/skill-audit/SKILL.md) with a tested script |
| Testing and verification | Kit | Same core idea in far less text: [`tdd`](../skills/tdd/SKILL.md) has 203 words, ECC's `tdd-workflow` 3,324 | Kept ours |
| Decision help | Both | ECC starts its critical voices as fresh subagents, so the conversation does not bias them. Ours ends with one recommendation and what would change it | [`council`](../skills/council/SKILL.md) can now start two independent voices for decisions that are hard to undo |
| German content | Kit | Legal and tax agents, prose check, German README | Kept ours |
| Languages and frameworks | ECC | Skills for Go, Rust, Kotlin, Django, Laravel, Spring and many more | Left out. If you need one, take that single skill from ECC |
| Support for other coding tools | ECC | Installers for Codex, Cursor, Gemini CLI, OpenCode and others | Left out. This kit is for Claude Code |

## What we left out on purpose

- **The volume.** An installed skill usually adds its description to every session and is one more candidate to pick from.
- **Fixed numbers** such as 80 % test coverage or 800 lines per file. They are easy to satisfy without making the code better.
- **The session observer.** ECC can learn from your work by storing tool inputs and outputs in local files. It redacts known secret patterns. Customer data and other confidential text do not follow a pattern, so we left it out. In ECC it belongs to the standard hook profile. You can install ECC without hooks, and the background analysis is off until you enable it.
- **Agents that must always run.** You decide when a change is worth a review.

## Which one should you take?

- **This kit** if you are starting with Claude Code and want a setup you can read completely.
- **ECC** if you work in several languages or with several coding tools and want to pick from a large collection.
- **Both** works too: start here and add single ECC skills. Read each one first, then run `/skill-audit`. Some names exist in both, for example `council` and `code-reviewer`. This installer saves your version before replacing it.
