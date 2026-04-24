---
name: docs-updater
description: >
  Update README.md when changes are meaningful to users.
  Use after adding features, changing installation steps,
  updating APIs, or modifying configuration. Use judgment —
  not every commit needs a README update.
version: 1.0.0
updated: 2025-01-01
changes:
  - Initial release
---

# Docs updater

## Scope — critical

Only ever modify README.md in the project root.
Project root is the directory that contains .claude/

Never modify:
  .claude/README.md
  README.md in any subdirectory
  Any other file

## When to update

Use judgment. Update README.md when the change is
meaningful to someone reading the project for the
first time or returning after time away.

Ask: would a user need to know about this change
to understand or use the project?

  Yes → update README
  No  → skip

When unsure:
  "Should I update the README for this change?"

Do not update for:
  - Bug fixes with no user-facing change
  - Internal refactors
  - Test changes only
  - Dependency bumps with no behavior change

## What to update

Update only the relevant section.
Never rewrite the entire README.
Never delete existing sections.
Never change the README structure unless explicitly asked.

If a section does not exist and the change warrants it:
  Add it.

## README sections Codi knows about

Read README sections from CLAUDE.md if specified.
Default sections:
  Overview, Installation, Usage, Configuration,
  API, Contributing, License

## Format

Keep the existing formatting style.
Match the tone and voice of the existing README.
Use the same heading levels already in use.
