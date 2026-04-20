---
name: linter
description: >
  Run the linter, attempt auto-fix, and report unfixable errors.
  Use after writing or modifying code, before running tests.
version: 1.0.0
updated: 2025-01-01
changes:
  - Initial release
---

# Linter

## How to run

Read the lint command from the Project section of CLAUDE.md.
Run it exactly as specified.

## Auto-fix

Before reporting errors attempt auto-fix.
Derive the auto-fix command at runtime:

  eslint .           → eslint . --fix
  flake8 .           → cannot auto-fix, skip
  rubocop            → rubocop -a
  golangci-lint run  → gofmt -w .
  cargo clippy       → cargo fix

If unsure whether auto-fix is available, try it.
If it fails or does not exist, skip and proceed to reporting.

## After auto-fix

Re-run the lint command.
If clean — continue pipeline.
If errors remain — halt.

## On unfixable errors

Stop the pipeline. Do not commit.

Report clearly:
  - Which files have errors
  - What the errors are
  - Whether they can be fixed manually

Ask the user:
  "Linting failed with errors I could not auto-fix.
   Would you like me to fix them?"

## If no lint command is defined

Continue the pipeline without linting.
Suggest adding one if the language supports it.
