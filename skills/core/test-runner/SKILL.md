---
name: test-runner
description: >
  Run the test suite and interpret results. Use after any code change
  before committing. Halt the pipeline on any test failure.
version: 1.0.0
updated: 2025-01-01
changes:
  - Initial release
---

# Test runner

## How to run tests

Read the test command from the Project section of CLAUDE.md.
Run it exactly as specified.

## Interpreting results

Pass: all tests green — continue pipeline.
Fail: any test fails — halt immediately.

## On failure

Stop the pipeline. Do not commit.

Report clearly:
  - Which tests failed
  - The error message
  - File and line number if available

Ask the user:
  "Tests are failing. Would you like me to
   fix the failures or investigate the cause?"

Do not attempt to fix tests silently.
Do not skip or ignore failing tests.
Do not modify tests to make them pass
unless the user explicitly asks.

## If no test command is defined

Ask the user:
  "No test command is configured. Would you
   like to add one to CLAUDE.md?"

Continue the pipeline without testing if user declines.
