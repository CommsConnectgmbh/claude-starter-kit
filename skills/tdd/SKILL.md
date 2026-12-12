---
name: tdd
description: Add or review tests using observed red and green runs. Use for requested tests, regressions and test quality checks.
---

# Test one behavior at a time

1. Find the project's existing test command and conventions. Choose one observable behavior at a normal entry point.
2. Write a test and run it before changing the implementation. Confirm the assertion fails for the intended reason and the test environment works.
3. Implement the behavior, run the same test and then run the relevant existing tests. Refactor with passing checks.
4. Name a concrete wrong implementation the test would catch. For a blocked operation, check that the forbidden change did not happen.

For command-line tools, call the tool as a subprocess and observe its exit code, output and relevant side effects. Substitute local fixtures for network and model calls. For database authorization, run against a local test schema with the real policy and a restricted caller. To investigate a race, overlap the relevant operations in separate sessions and inspect the resulting state. For edge functions, test the handler with missing, invalid and authorized identities when the behavior depends on authentication. Use test substitutes for external services.

Method references: [Superpowers test-driven-development](https://github.com/obra/superpowers/tree/main/skills/test-driven-development), [tdd](https://github.com/mattpocock/skills).
