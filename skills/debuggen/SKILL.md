---
name: debuggen
description: Reproduce a specific software bug or performance regression, measure its cause and verify the fix with a regression test.
---

# Debug a specific defect

1. Build a repeatable check that fails for the reported symptom. Record the input, environment and expected and observed behavior. Wait for a relevant condition when testing asynchronous behavior. If you cannot reproduce the defect, report what you tried and which observation is missing.
2. Remove inputs, steps and dependencies one at a time until you have a small reproduction.
3. If the cause is still unclear, rank plausible hypotheses by evidence. For each, identify an observation that would distinguish it from the others. Change one variable per check.
4. Measure inputs and outputs at the relevant system boundaries. Find the first unexpected observation. Redact secrets before saving or sharing logs.
5. Fix the confirmed cause. Run the same regression test and repeat the original flow with representative inputs. Remove temporary diagnostics and report any remaining verification gaps.

Method references: [Superpowers systematic-debugging](https://github.com/obra/superpowers/tree/main/skills/systematic-debugging), [diagnosing-bugs](https://github.com/mattpocock/skills).
