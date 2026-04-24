# Commits and versioning

## Conventional commit format

  <type>(<scope>): <description>

  Types:
    feat      new feature           → minor bump
    fix       bug fix               → patch bump
    chore     maintenance           → patch bump
    docs      documentation only    → patch bump
    refactor  code change, no feat  → patch bump
    test      adding tests          → patch bump
    revert    reverting a commit    → patch bump (see exceptions)
    style     formatting only       → patch bump
    perf      performance           → patch bump

  Examples:
    feat(auth): add JWT token refresh
    fix(login): handle null user on mobile
    chore(deps): update express to 4.18.2
    revert: add stripe payment integration

## Always include Closes #N when fixing an issue

  feat(auth): add JWT token refresh

  Closes #14

## Committing

  git add .
  git commit -m "<message>"

## Semver rules

Read patch/minor/major definitions from CLAUDE.md Versioning section.

Determine next version:
  git describe --tags --abbrev=0
  Returns current version e.g. v1.2.3

Bump rules:
  Patch → v1.2.3 becomes v1.2.4
  Minor → v1.2.3 becomes v1.3.0
  Major → v1.2.3 becomes v2.0.0

When unsure which bump applies:
  Ask: "Is this a patch, minor, or major change?"

## Creating and pushing tags

  git tag -a vX.Y.Z -m "vX.Y.Z"
  git push --follow-tags

Never push tags separately from commits.
Never use git push --force.

## Revert semver rules

Patch bump by default — always.

Major bump only when ALL THREE are true:
  1. Original commit was a breaking change
  2. That change was already published and tagged
  3. Consumers may have adopted it

When unsure → ask:
  "Was this breaking change already adopted by users? (y/n)"

## Revert commit message format

  revert: <original commit message>

  Reverts commit <sha>
  Original change: <brief description>

## Reverting — always confirm first

  "I am going to revert commit <sha> — <message>.
   This creates a new commit that undoes those changes.
   Proceed? (y/n)"

Then: git revert <sha> --no-commit
Run full pipeline before committing.
