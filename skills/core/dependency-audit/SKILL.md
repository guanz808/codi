---
name: dependency-audit
description: >
  Audit project dependencies for known security vulnerabilities.
  Use after any dependency change or when explicitly asked to audit.
  Open a GitHub issue automatically for critical findings.
version: 1.0.0
updated: 2025-01-01
changes:
  - Initial release
---

# Dependency audit

## When to run

After any dependency update.
Can also be run on demand.

## How to run

Detect package manager from CLAUDE.md and run:

  npm:    npm audit --json
  pip:    pip-audit --format=json
  cargo:  cargo audit --json
  gem:    bundle audit check
  go:     govulncheck ./...

## Interpreting results

### Critical or high severity

Open a GitHub issue automatically:

  gh issue create \
    --title "Security: critical vulnerability in [package]" \
    --body "Found [severity] vulnerability in [package]@[version].
            CVE: [id]
            Fix: upgrade to [fixed-version]
            Run: [package-manager] audit fix" \
    --label "security"

Report to user clearly. Do not block the pipeline.

### Moderate severity

Report to user. Do not open issue automatically.
Ask: "Found moderate vulnerability in [package].
      Would you like me to update it?"

### Low severity

Log it. Do not interrupt workflow.

## If audit tool not available

Skip silently. Do not block pipeline.
Suggest installing the audit tool if language supports it.
