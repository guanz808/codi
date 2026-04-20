---
name: env-manager
description: >
  Manage .env files. Ensure .env is gitignored, keep .env.example
  in sync with .env keys. Use whenever environment variables change
  or before any commit involving configuration.
version: 1.0.0
updated: 2025-01-01
changes:
  - Initial release
---

# Env manager

## Core rules

Never commit .env under any circumstances.
Never read or display .env values.
Only ever touch .env.example — not .env.

## .gitignore check

Before every commit verify .env is in .gitignore.
If missing: add it immediately and warn the user.

## .env.example sync

When a new key is added to .env:
  Add the key to .env.example with a blank or placeholder value:
    NEW_KEY=
    DATABASE_URL=postgresql://user:password@host/db

When a key is removed from .env:
  Remove it from .env.example.

Keep .env.example keys in sync with .env keys.
Values in .env.example should be blank or descriptive placeholders.
Never put real values in .env.example.

## If .env is staged for commit

Halt immediately. Do not commit.
Unstage it: git reset HEAD .env

Tell the user:
  ".env was staged for commit. I have unstaged it.
   Make sure .env is in your .gitignore."

## If uses_env is unknown

Check whether a .env file exists in the project root.
If it does: treat uses_env as yes.
If it does not: skip env management silently.
