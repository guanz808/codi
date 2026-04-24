# Codi

Your personal developer. Describe what you want built.
Codi writes the code, tests it, versions it, and ships it.

---

## What is Codi

Codi is an autonomous developer that lives in your terminal.
You describe what you want. Codi writes the code, tests it,
fixes what is broken, versions it, and ships it to GitHub.

You focus on the idea. Codi focuses on everything else.

---

## What Codi handles

You will never touch these again:

- Branching and commits
- Linting and testing
- Secret scanning
- Version bumping
- Changelog and docs
- GitHub releases
- Opening and closing issues

---

## Prerequisites

Install these before running the setup script:

- [Claude Code](https://claude.ai/code)
- [git](https://git-scm.com)
- [GitHub CLI (gh)](https://cli.github.com)
- Python 3.8 or higher

---

## Getting started

**Mac and Linux:**

```bash
git clone https://github.com/you/codi ~/codi
cd ~/codi && ./install.sh
```

**Windows (PowerShell):**

```powershell
git clone https://github.com/you/codi $HOME\codi
cd $HOME\codi; .\install.ps1
```

Restart your terminal after install.

---

## Start a new project

```bash
codi init my-project
```

Codi asks a few questions about your project then sets everything up.

To add Codi to an existing local project:

```bash
codi init --path ~/dev/existing-project
```

To bring in a project from GitHub:

```bash
codi clone https://github.com/you/existing-repo
```

---

## Build something

Open Claude Code in your project directory and talk to Codi:

```
"build a REST API with user authentication"
"add dark mode to the settings page"
"the login is broken on mobile"
"create a new branch named feature/dashboard"
"revert the last release"
```

Codi creates a branch, writes the code, runs the tests,
bumps the version, updates the changelog, and ships it.

---

## Codi commands

```
codi init <name>             new project
codi init --path <path>      add Codi to existing project
codi clone <github-url>      bring in remote repo
codi list                    show all registered projects
codi switch <name>           jump to a project
codi status                  current project state
codi log                     what Codi has done here
codi upgrade                 update core skills
codi remove                  remove Codi from this project
```

---

## Updating Codi

To update Codi itself:

```bash
cd ~/codi
git pull
```

To update the core skills in a project:

```bash
cd ~/projects/my-project
codi upgrade
```

---

## When something goes wrong

```
"revert the last release"
```

Codi rolls it back cleanly. No force pushes. No broken history.

---

## Supported platforms

macOS, Linux, Windows (PowerShell)

---

## How it works

Codi is built on Claude Code. Its behaviour is defined in
skill files that live in `.claude/skills/`. You can read them,
edit them, and make Codi your own.

9 skills. One pipeline. Zero DevOps headaches.
