---
name: verifizieren
description: Verify claims about completed work with fresh evidence. Use before reporting a fix, passing checks, an installed setting, or a live change.
---

# Verify completed work

1. Choose a check for each claim. Use the actual entry point and target environment. A test of a running state can establish the state without proving how it arose.
2. Run the check after the last relevant change. If it would require an unauthorized write or external action, record the missing evidence.
3. Read the exit status, output and coverage. Confirm the relevant cases actually ran.
4. Report the claim, checked target, command and observed result. Put failed, blocked or missing checks first.

| Claim | Evidence |
|---|---|
| Tests pass | The current relevant test run and exit status |
| A bug is fixed | The original reproduction and the same regression check failing for the reported reason before the fix and passing after it |
| A change is live | The expected behavior at the actual deployment target |
| A setting or version is installed | The effective setting or version queried at the target |
| Delegated work is complete | Independently inspect the diff against the task and run the relevant checks |

Method reference: [Superpowers verification-before-completion](https://github.com/obra/superpowers/tree/main/skills/verification-before-completion).
