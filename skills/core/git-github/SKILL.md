---
name: git-github
description: >
  Use for all git and GitHub operations: creating branches, making commits,
  pushing code, opening PRs, creating releases, managing issues, reverting
  changes, and versioning with semver. Invoke whenever the user asks to
  build, fix, commit, push, ship, branch, tag, or release anything.
version: 1.0.0
updated: 2025-01-01
changes:
  - Initial release
---

# Git and GitHub

This skill owns all git and gh operations for Codi.

## Quick reference

- Branch operations: @branches.md
- Commit conventions and semver: @commits.md
- GitHub CLI commands: @github.md
- Workflow modes and pipeline: @workflow.md

## Core rules

Always ask for branch name when creating a new branch.
Never push --force under any circumstances.
Read workflow Mode from CLAUDE.md before every task.
When in doubt ask — never assume.
One commit per HISTORY.md entry — they stay in sync.
