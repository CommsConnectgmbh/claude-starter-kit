---
name: review-feedback
description: Evaluate existing code review findings against the current code, reproduce them where practical, and act on confirmed findings.
---

# Check existing review findings

1. Read the assignment and all findings. Merge duplicates, identify the call sites and clarify the expected behavior.
2. Check each finding against the current code, its callers and relevant tests. Reproduce the behavior when practical. Track defects that predate the change separately.
3. Record the location, expected and actual behavior, evidence and a verdict for each finding. Use confirmed, partly confirmed, rejected or open. Explain which part is supported and what remains uncertain.
4. Fix confirmed findings in order of impact and rerun the affected checks. Report blockers and verification gaps first, then fixes and the evidence for rejected findings.

Method reference: [Superpowers receiving-code-review](https://github.com/obra/superpowers/tree/main/skills/receiving-code-review).
