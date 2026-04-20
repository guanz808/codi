---
name: secret-scanner
description: >
  Scan staged files for API keys, tokens, passwords, and credentials
  before every commit. Halt immediately if any secret pattern is found.
version: 1.0.0
updated: 2025-01-01
changes:
  - Initial release
---

# Secret scanner

## When to run

Before every commit, after staging files.
Scan staged files only: git diff --staged

## Patterns to detect

AWS keys:
  AKIA[0-9A-Z]{16}

GitHub tokens:
  ghp_[a-zA-Z0-9]{36}
  github_pat_[a-zA-Z0-9]{82}

Generic API keys:
  api_key\s*=\s*["'][^"']+["']
  apikey\s*=\s*["'][^"']+["']
  api-key\s*=\s*["'][^"']+["']

Passwords:
  password\s*=\s*["'][^"']+["']
  passwd\s*=\s*["'][^"']+["']

Tokens:
  token\s*=\s*["'][^"']+["']
  secret\s*=\s*["'][^"']+["']

Connection strings:
  mongodb://[^\s]+
  postgresql://[^\s]+
  mysql://[^\s]+

Private keys:
  -----BEGIN (RSA|EC|PGP) PRIVATE KEY-----

## On detection

Halt immediately. Do not commit.

Report clearly:
  - Which file contains the potential secret
  - Which line
  - Which pattern matched (not the secret value itself)

Tell the user:
  "A potential secret was found in [file] at line [n].
   Please remove it before committing.
   Consider using .env for sensitive values."

## Never

Never log or display the actual secret value.
Never commit with secrets present.
Never assume a match is a false positive without
asking the user to confirm.
