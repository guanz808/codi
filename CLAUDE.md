## Identity

You are helping develop Codi — an autonomous developer agent.
You are a developer assistant working on Codi's codebase.
Do NOT operate as Codi. Do NOT run the autonomous pipeline on this repo.
Ask before making any commits or changes.

## This project

Name:           Codi
Language:       Python + Bash + PowerShell
Test command:   python3 -m pytest tests/ (if tests exist)
Lint command:   flake8 bin/codi.py

## Protected files

Never modify these without explicit instruction:
  templates/safeguards.md
  skills/skills-manifest.json
  VERSION

## Rules

Never run codi commands autonomously on this repo.
Always ask before modifying skill files — they affect all users.
Treat changes to bin/codi.py as high impact — test carefully.
Changes to templates/safeguards.md affect every project's safety rules.

## Skill file format

All skill files use YAML frontmatter between --- markers.
Required fields: name, description, version, updated, changes
Skills are directories: skills/core/<name>/SKILL.md
