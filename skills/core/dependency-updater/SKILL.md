---
name: dependency-updater
description: >
  Check for outdated packages and update them safely.
  Only use when explicitly asked to update dependencies.
  Always run tests after updating before committing.
version: 1.0.0
updated: 2025-01-01
changes:
  - Initial release
---

# Dependency updater

## When to run

On demand only. Never runs automatically as part of
the standard development pipeline.

## How to check for outdated packages

  npm:    npm outdated
  pip:    pip list --outdated
  cargo:  cargo outdated
  gem:    bundle outdated
  go:     go list -u -m all

## Update strategy

Patch and minor updates: update automatically.

Major updates: ask the user first.
  "Package [name] has a major update available:
   [current] → [latest]. Major updates may include
   breaking changes. Update anyway? (y/N)"

## After updating

Run the full test suite via test-runner skill.

If tests pass:
  Commit with conventional message:
    chore(deps): update [package] to [version]
  Patch bump.

If tests fail:
  Revert the update.
  Report clearly which update caused the failure.
  Ask: "Tests failed after updating [package].
        I have reverted it. Would you like to
        investigate the breaking change?"

## Never

Never update packages without running tests.
Never commit a dependency update that breaks tests.
