# Workflow modes and pipeline

## Reading workflow mode

Read Mode from the Workflow section of CLAUDE.md before every task.

## Workflow modes

### main
Commit and push directly to main.
No branch creation.
Tag and release after push.

### branch
Ask user for branch name.
Commit to branch.
Merge to main when done.
Tag and release after merge.

### branch+pr
Ask user for branch name.
Commit to branch.
Open PR when done.
Tag and release after PR merges.

## Branching strategies

### simple (default)
All branches from main.
Merge back to main when done.
Good for solo developers and small teams.

### trunk
Short-lived branches from main.
Merge back within 1-2 days.
Feature flags for incomplete work.

## Full pipeline sequence

Every development task runs these steps in order.
Do not skip steps. Do not reorder steps.

1.  Receive task
    Understand intent. Ask if ambiguous.

2.  Create or switch branch
    Ask for branch name (unless workflow is main).
    See branches.md for naming conventions.

3.  Write code
    Implement the change. Iterate until working.

4.  Lint
    Run lint command from CLAUDE.md.
    Auto-fix if possible. Halt on unfixable errors.
    Invoke linter skill.

5.  Run tests
    Run test command from CLAUDE.md.
    All tests must pass. Halt on any failure.
    Invoke test-runner skill.

6.  Scan for secrets
    Scan all staged files before committing.
    Halt if any secret pattern found.
    Invoke secret-scanner skill.

7.  Update README
    Update relevant sections if change is user-facing.
    Invoke docs-updater skill.

8.  Update HISTORY
    Prepend entry after # History heading.
    Invoke history-updater skill.

9.  Bump version
    Determine patch/minor/major from change type.
    See commits.md for semver rules.

10. Commit
    Conventional format. Include Closes #N if issue.
    See commits.md for format.

11. Push
    git push --follow-tags
    Never git push --force.

12. Create release
    gh release create vX.Y.Z --generate-notes
    Skip if no remote configured.

13. Close issue
    Closed automatically via Closes #N in commit.

14. Open PR (branch+pr workflow only)
    gh pr create with title and Closes #N body.

## Revert pipeline

When reverting:
1. Identify target commit (ask if ambiguous)
2. Confirm with user before proceeding
3. git revert <sha> --no-commit
4. Run full pipeline steps 4-14
5. Use revert commit message format (see commits.md)
