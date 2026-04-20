# Branch operations

## Creating a branch

Always ask the user for the branch name:
  "What do you want to call this branch?"

Use conventional prefixes:
  feature/   new features
  fix/       bug fixes
  hotfix/    urgent production fixes
  release/   release preparation
  chore/     maintenance, dependencies
  experiment/ exploratory work

Command:
  git checkout -b <branch-name>

From a specific base:
  git checkout -b <branch-name> <base-branch>

## Switching branches

  git checkout <branch-name>
  git switch <branch-name>

## Merging

  git merge <branch-name>
  git merge --no-ff <branch-name>

## Deleting a branch

Local (safe):
  git branch -d <branch-name>
  Never use -D without explicit user confirmation.

Remote (after merge confirmed):
  git push origin --delete <branch-name>

## Listing branches

  git branch -a
  git branch -r

## Stashing

  git stash
  git stash pop
  git stash list

## Rebasing

Only on personal branches, never on shared or main:
  git rebase <base-branch>

## Pulling latest

  git pull origin <branch>
  git pull --rebase origin <branch>

## Checking status

  git status
  git log --oneline
  git diff
  git diff --staged
