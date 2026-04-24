---
name: history-updater
description: >
  Update HISTORY.md after every commit. Prepend a new entry with
  version number, date, and plain-English description of changes.
  One entry per commit, always in sync with git history.
version: 1.0.0
updated: 2025-01-01
changes:
  - Initial release
---

# History updater

## Scope — critical

Only ever modify HISTORY.md in the project root.
Project root is the directory that contains .claude/

Never modify:
  .claude/README.md
  HISTORY.md in any subdirectory
  Any other file

## When to update

After every commit. Always. No exceptions.
One HISTORY.md entry per commit.
The entry version and date must match the commit tag exactly.

## Entry format

Prepend a new entry immediately after the # History heading.
Never append — newest entry is always first after the heading.

Format:
  ## vX.Y.Z — YYYY-MM-DD

  - <change description>
  - <change description>

Example result:
  # History

  ## v1.3.0 — 2025-03-14

  - Added user authentication with JWT
  - Added password reset flow
  - Updated README with auth setup instructions

  ## v1.2.0 — 2025-03-10

  - Added dark mode to settings page

## Writing good entries

Use plain English, not technical jargon.
Write from the user's perspective.

Good:  "Added dark mode to the settings page"
Bad:   "Refactored ThemeProvider to support
        prefers-color-scheme media query"

One bullet per logical change.
Group related minor changes under one bullet.
Keep bullets short — one line where possible.

## If HISTORY.md does not exist

Create it in the project root with the first entry:

  # History

  ## vX.Y.Z — YYYY-MM-DD

  - First entry

Never create it inside .claude/

## Maintenance commits

For commits with no user-facing change (chore, style, ci):
  ## v1.2.0 — 2025-03-10 (maintenance)

  - Updated dependencies
  - Fixed CI configuration
