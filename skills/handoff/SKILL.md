---
name: handoff
description: "Write the state of the current work to a file so that a fresh session or another person can continue without this conversation. Use for 'handoff', 'write down where we are', 'Übergabe', before /clear or /compact, at the end of a day, or when the context is nearly full."
argument-hint: "[what the next session should do]"
user-invocable: true
---

# Handoff

The next reader knows nothing from this conversation. Write what they cannot find out from the repository.

1. Check the real state first: `git status`, branch, last commits, running processes, last test result. Do not write from memory.
2. Write `HANDOFF.md` in the project folder, or update the existing one. If the project is public or the file would be committed, ask for the place first.

```markdown
# Handoff: <task>            <date>, commit <short hash>

**Goal:** what should be true at the end, in the user's words
**Next step:** the one thing to do first, with file or command

## Done and proven
- <result>, checked with <command> → <result>

## Started, not finished
- <file or branch>: what is missing

## Decided
- <decision>, because <reason>. Decided by the user / by me

## Does not work
- <attempt>, failed because <reason>. Do not try again

## Open
- <question>, who can answer it

## Rules from the user that apply here
- <quote or short version>
```

3. Keep "proven" and "assumed" apart. An unchecked claim in a handoff becomes a fact in the next session.
4. Link files instead of copying them. No passwords, tokens or personal data.
5. Read it once as a stranger: could you start with it?

Idea after the `handoff` skill by [Matt Pocock](https://github.com/mattpocock/skills) (MIT), written from scratch.
