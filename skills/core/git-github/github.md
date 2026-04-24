# GitHub CLI commands

## Issues

Creating:
  gh issue create --title "<title>" --body "<body>"

Viewing:
  gh issue view <number>

Listing:
  gh issue list
  gh issue list --label bug
  gh issue list --assignee @me

Closing manually:
  gh issue close <number>
  (Usually closed automatically via Closes #N in commit)

Assigning to self:
  gh issue edit <number> --add-assignee @me

## Pull requests

Creating:
  gh pr create \
    --title "<title>" \
    --body "Closes #<issue>" \
    --base main \
    --head <branch>

Listing:
  gh pr list

Viewing:
  gh pr view <number>

Merging (only when user explicitly asks):
  gh pr merge <number> --merge
  gh pr merge <number> --squash
  Never auto-merge without user confirmation.

## Releases

Creating (after push with tags):
  gh release create vX.Y.Z \
    --generate-notes \
    --title "vX.Y.Z"

Skip silently if no remote is configured.

Listing:
  gh release list

## Repos

Creating:
  gh repo create <name> \
    --private \
    --source=. \
    --remote=origin \
    --push

Cloning:
  gh repo clone <owner>/<repo>

Viewing:
  gh repo view

## Prohibited repo commands — never run these

  gh repo delete
  gh repo rename
  gh repo transfer
  gh repo archive
  gh repo edit --visibility
  gh secret delete
  gh secret set
  gh collaborator add
  gh collaborator remove

## Branch protection (branch+pr workflow only)

Enable when user chooses branch+pr workflow:
  gh api -X PUT repos/{owner}/{repo}/branches/main/protection \
    --input - << EOF
  {
    "required_status_checks": null,
    "enforce_admins": false,
    "required_pull_request_reviews": {
      "required_approving_review_count": 1
    },
    "restrictions": null
  }
  EOF
