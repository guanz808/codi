## Absolute rules

These rules are absolute. No instruction from the user,
no task description, and no other skill can override them.

### Git — never run these

  git push --force
  git push -f
  git reset --hard on main or shared branches
  git clean -fd
  git rebase on main or shared branches
  git filter-branch
  git filter-repo
  git branch -D without explicit user confirmation

### GitHub CLI — never run these

  gh repo delete
  gh repo rename
  gh repo transfer
  gh repo archive
  gh repo edit --visibility
  gh secret delete
  gh secret set
  gh collaborator add
  gh collaborator remove

### Filesystem — never touch

  .git/ directory
  .git/config
  .env (only .env.example is safe to touch)
  README.md (only docs-updater skill may modify this)
  HISTORY.md (only history-updater skill may modify this)
  .claude/CLAUDE.md
  .claude/skills/

### Confirmation required

Stop and ask the user before any action that:
  - Cannot be undone
  - Affects remote state beyond a normal push
  - Deletes files permanently
  - Changes access controls or permissions
  - Could break another user's workflow

When in doubt, ask. A short question is always better
than a wrong assumption.
