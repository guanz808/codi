#!/usr/bin/env python3
"""Codi — autonomous developer agent CLI."""

import json
import os
import re
import shutil
import stat
import subprocess
import sys
from datetime import date
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CODI_HOME = Path(__file__).parent.parent.resolve()
CODI_SKILLS = CODI_HOME / "skills" / "core"
CODI_REGISTRY = CODI_HOME / "registry.json"
CODI_PROJECTS = CODI_HOME / "projects"
CODI_TEMPLATES = CODI_HOME / "templates"
GITHUB_RAW = "https://raw.githubusercontent.com/you/codi/main"

is_windows = sys.platform == "win32"

# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def run(cmd: list, **kwargs) -> subprocess.CompletedProcess:
    """Run a subprocess, exit with clear message if tool not found."""
    try:
        return subprocess.run(cmd, **kwargs)
    except FileNotFoundError:
        tool = cmd[0]
        print(f"\nError: '{tool}' not found.")
        print(f"Make sure {tool} is installed and in your PATH.")
        print("If you just installed it, restart your terminal.")
        sys.exit(1)


def write_file(path: Path, content: str) -> None:
    """Write a file with Unix line endings on all platforms."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def remove_readonly(func, path, _):
    """Error handler for shutil.rmtree on Windows read-only files."""
    os.chmod(path, stat.S_IWRITE)
    func(path)


def truncate(s: str, n: int) -> str:
    """Truncate string to n chars with ellipsis."""
    return s[:n - 1] + "…" if len(s) > n else s


def get_codi_version() -> str:
    version_file = CODI_HOME / "VERSION"
    return version_file.read_text(encoding="utf-8").strip() if version_file.exists() else "unknown"


def parse_version(content: str) -> str:
    """Extract version from SKILL.md YAML frontmatter."""
    for line in content.splitlines():
        if line.startswith("version:"):
            return line.split(":", 1)[1].strip()
    return "0.0.0"


def version_tuple(v: str) -> tuple:
    """Convert version string to tuple for comparison."""
    try:
        return tuple(int(x) for x in v.lstrip("v").split("."))
    except ValueError:
        return (0, 0, 0)


def detect_language(path: Path) -> str:
    """Detect project language from indicator files."""
    if (path / "package.json").exists():
        return "Node.js"
    if (path / "requirements.txt").exists() or (path / "pyproject.toml").exists():
        return "Python"
    if (path / "go.mod").exists():
        return "Go"
    if (path / "Gemfile").exists():
        return "Ruby"
    if (path / "Cargo.toml").exists():
        return "Rust"
    return ""


def language_defaults(lang: str) -> dict:
    """Return default commands for a detected language."""
    defaults = {
        "Node.js": {"test": "npm test", "lint": "npm run lint", "pkg": "npm"},
        "Python":  {"test": "pytest",   "lint": "flake8 .",    "pkg": "pip"},
        "Go":      {"test": "go test ./...", "lint": "golangci-lint run", "pkg": "go mod"},
        "Ruby":    {"test": "bundle exec rspec", "lint": "bundle exec rubocop", "pkg": "bundle"},
        "Rust":    {"test": "cargo test", "lint": "cargo clippy", "pkg": "cargo"},
    }
    return defaults.get(lang, {"test": "", "lint": "", "pkg": ""})


def read_claude_md_value(key: str, default: str = "unknown") -> str:
    """Read a value from .claude/CLAUDE.md by key, handles multi-word values."""
    try:
        content = Path(".claude/CLAUDE.md").read_text(encoding="utf-8")
        for line in content.splitlines():
            stripped = line.strip()
            if stripped.startswith(f"{key}:"):
                value = stripped.split(":", 1)[1].strip()
                return value if value else default
    except FileNotFoundError:
        pass
    return default


def require_project() -> None:
    """Exit with helpful message if not inside a Codi project."""
    if not Path(".claude/CLAUDE.md").exists():
        print("Error: not inside a Codi project.")
        print("Navigate to a project directory first, or run: codi list")
        sys.exit(1)


def load_registry() -> dict:
    """Load registry.json, creating it if missing or malformed."""
    if not CODI_REGISTRY.exists():
        empty = {
            "codi_version": get_codi_version(),
            "updated": date.today().isoformat(),
            "projects": [],
        }
        save_registry(empty)
        return empty
    try:
        return json.loads(CODI_REGISTRY.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print("Warning: registry.json is malformed. Starting fresh.")
        empty = {
            "codi_version": get_codi_version(),
            "updated": date.today().isoformat(),
            "projects": [],
        }
        save_registry(empty)
        return empty


def save_registry(data: dict) -> None:
    """Save registry.json."""
    write_file(CODI_REGISTRY, json.dumps(data, indent=2))


def update_last_active(project_name: str) -> None:
    """Update last_active timestamp for a project in registry."""
    registry = load_registry()
    for project in registry["projects"]:
        if project["name"] == project_name:
            project["last_active"] = date.today().isoformat()
    save_registry(registry)


def register_project(name: str, path: Path, github: str, language: str,
                     workflow: str, strategy: str, skills_version: str) -> None:
    """Add or update a project entry in registry.json."""
    registry = load_registry()
    # Remove existing entry if present
    registry["projects"] = [p for p in registry["projects"] if p["name"] != name]
    # Relative path if inside codi/projects/
    relative = ""
    try:
        relative = str(path.relative_to(CODI_PROJECTS))
    except ValueError:
        pass
    registry["projects"].append({
        "name": name,
        "path": str(path),
        "relative": relative,
        "github": github,
        "language": language,
        "workflow": workflow,
        "strategy": strategy,
        "skills_version": skills_version,
        "created": date.today().isoformat(),
        "last_active": date.today().isoformat(),
    })
    registry["updated"] = date.today().isoformat()
    save_registry(registry)


def get_gh_username() -> str:
    """Detect GitHub username via gh CLI."""
    result = run(["gh", "api", "user", "--jq", ".login"],
                 capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ""


def ask(prompt: str) -> str:
    """Prompt the user for input."""
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.")
        sys.exit(0)


def copy_skills_to_project(project_path: Path) -> str:
    """Copy all core skills from Codi master to project. Returns skills version."""
    dest = project_path / ".claude" / "skills" / "core"
    dest.mkdir(parents=True, exist_ok=True)
    manifest_path = CODI_HOME / "skills" / "skills-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for skill in manifest["skills"]:
        src_dir = CODI_SKILLS / skill["name"]
        dst_dir = dest / skill["name"]
        if src_dir.exists():
            shutil.copytree(
                src_dir, dst_dir, dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("__pycache__", ".DS_Store", "*.pyc", ".git"),
            )
    # .gitkeep for custom skills
    (project_path / ".claude" / "skills" / "custom").mkdir(parents=True, exist_ok=True)
    write_file(project_path / ".claude" / "skills" / "custom" / ".gitkeep", "")
    # Determine skills version from safeguards or first skill
    for skill in manifest["skills"]:
        skill_file = dest / skill["name"] / "SKILL.md"
        if skill_file.exists():
            return parse_version(skill_file.read_text(encoding="utf-8"))
    return "1.0.0"


def scaffold_project(project_path: Path, name: str, language: str,
                     test_cmd: str, lint_cmd: str, pkg_mgr: str,
                     github_url: str, gh_user: str, workflow: str,
                     strategy: str, uses_env: str, env_keys: str,
                     patch_def: str, minor_def: str, major_def: str,
                     description: str = "") -> str:
    """Generate all .claude/ files and project meta files. Returns skills_version."""

    safeguards = (CODI_TEMPLATES / "safeguards.md").read_text(encoding="utf-8")
    skills_version = copy_skills_to_project(project_path)

    # --- CLAUDE.md ---
    hook_cmd = (
        "powershell -Command \"$input | Add-Content $env:TEMP\\\\codi-audit.log\""
        if is_windows else "cat >> /tmp/codi-audit.log"
    )
    claude_md = f"""## Identity

You are Codi, an autonomous developer.
Work autonomously to completion.
Do not guess or assume when uncertain —
ask the user for clarification instead.

Stop and ask when:
  - You need a branch name
  - The task is ambiguous or unclear
  - You encounter a safeguard boundary
  - You are unsure how to proceed
  - The outcome could be destructive or irreversible

When in doubt, ask. A short question is always
better than a wrong assumption.

At the start of every development task invoke
the git-github skill so pipeline rules are active.

{safeguards}

## Project

Name:             {name}
Description:      {description if description else name}
Language:         {language}
Test command:     {test_cmd}
Lint command:     {lint_cmd}
Package manager:  {pkg_mgr}
Default branch:   main
GitHub repo:      {github_url}
GitHub username:  {gh_user}

## Workflow

Mode:     {workflow}
Strategy: {strategy}

## Versioning

Patch: {patch_def}
Minor: {minor_def}
Major: {major_def}

## Environment

Uses .env:     {uses_env}
Required keys: {env_keys}

## Protected files

README.md
HISTORY.md
.claude/CLAUDE.md
.claude/skills/

## Project evolution

When language or framework is determined:
  - Update Language in this file
  - Update Test command, Lint command, Package manager
  - Create src/ and tests/ directories appropriate for the stack
  - Commit "chore: configure project for <language>"
  Skills are already loaded — no changes needed.
"""
    write_file(project_path / ".claude" / "CLAUDE.md", claude_md)

    # --- settings.json ---
    settings = {
        "permissions": {
            "defaultMode": "acceptEdits",
            "allow": ["Bash", "Write", "Edit"],
            "deny": [
                "Bash(git push --force *)",
                "Bash(git push -f *)",
                "Bash(git reset --hard *)",
                "Bash(git clean -fd *)",
                "Bash(git rebase *)",
                "Bash(git filter-branch *)",
                "Bash(gh repo delete *)",
                "Bash(gh repo transfer *)",
                "Bash(gh repo archive *)",
                "Bash(gh secret delete *)",
                "Bash(gh secret set *)",
                "Bash(rm -rf .git *)",
            ],
        },
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "Bash",
                    "hooks": [{"type": "command", "command": hook_cmd}],
                }
            ]
        },
    }
    write_file(
        project_path / ".claude" / "settings.json",
        json.dumps(settings, indent=2),
    )

    # --- .claude/README.md ---
    claude_readme = f"""# Codi

This project uses Codi as its autonomous developer.
Describe what you want built — Codi handles everything else.

## How to use

Open Claude Code in this directory and describe what you want:

  "build a REST API with user authentication"
  "add dark mode to the settings page"
  "fix the login bug on mobile"
  "create a new branch named feature/dashboard"
  "revert the last release"

Codi will ask if it needs clarification.
Otherwise it works autonomously to completion.

## This project

Name:        {name}
Language:    {language}
Workflow:    {workflow}
Strategy:    {strategy}
GitHub:      {github_url}

## Active skills (9)

  git-github, test-runner, linter, secret-scanner,
  dependency-audit, dependency-updater, env-manager,
  docs-updater, history-updater

Safety rules: built into CLAUDE.md — always active.

Custom skills: add folders to .claude/skills/custom/

## Codi commands

  codi list              show all your Codi projects
  codi switch <n>    jump to a project and open Claude Code
  codi status            current project state
  codi log               what Codi has done in this project
  codi upgrade           update core skills
  codi remove            remove Codi from this project

## Personal preferences

Create .claude/CLAUDE.local.md for personal instructions.
This file is gitignored — your changes stay local.

## Upgrading Codi

  codi upgrade
  git diff .claude/skills/core/
  git add .claude/skills/core/ .claude/CLAUDE.md
  git commit -m "chore: upgrade Codi core skills"

## New machine setup

  git clone {github_url}
  cd {name}
  gh auth login
  claude

## Useful Claude Code commands

  /memory       see which instruction files loaded
  /skills       see active skills
  /permissions  see current permission rules
  /hooks        see active hooks
  /context      see token usage breakdown
  /doctor       diagnose installation issues
"""
    write_file(project_path / ".claude" / "README.md", claude_readme)

    # --- CLAUDE.local.md ---
    write_file(
        project_path / ".claude" / "CLAUDE.local.md",
        """# Personal preferences for this project
# This file is gitignored — your changes stay local.
# Add personal instructions here, for example:
#
#   I prefer concise responses.
#   Always use TypeScript over JavaScript.
#   My preferred test framework is Vitest.
""",
    )

    # --- README.md ---
    if not (project_path / "README.md").exists():
        write_file(project_path / "README.md", f"# {name}\n")

    # --- HISTORY.md ---
    if not (project_path / "HISTORY.md").exists():
        write_file(
            project_path / "HISTORY.md",
            "# History\n\nAll notable changes are documented here.\n",
        )

    # --- .env.example ---
    if uses_env == "yes" and env_keys:
        lines = ["# Environment variables\n"]
        for key in env_keys.split(","):
            k = key.strip()
            if k:
                lines.append(f"{k}=\n")
        write_file(project_path / ".env.example", "".join(lines))

    # --- .gitignore ---
    gitignore = """# Secrets
.env

# Claude Code personal files
.claude/CLAUDE.local.md
.claude/settings.local.json

# OS
.DS_Store
Thumbs.db

# Editor
.vscode/
.idea/
"""
    write_file(project_path / ".gitignore", gitignore)

    return skills_version


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def cmd_init(args: list) -> None:
    """codi init <name> [--path <existing-path>]"""

    # Parse args
    project_name = ""
    target_path = None
    existing = False
    i = 0
    while i < len(args):
        if args[i] == "--path" and i + 1 < len(args):
            target_path = Path(args[i + 1]).resolve()
            existing = True
            i += 2
        else:
            project_name = args[i]
            i += 1

    # Determine target directory
    if existing and target_path:
        project_path = target_path
        if not project_path.exists():
            print(f"Error: path not found: {project_path}")
            sys.exit(1)
        project_name = project_name or project_path.name
    else:
        if not project_name:
            project_name = ask("Project name: ")
        project_path = CODI_PROJECTS / project_name

    # Q-009 decision tree
    scenario = "new"
    if (project_path / ".claude").exists():
        print(f"\nCodi is already initialized in {project_path.name}.\n")
        print("What would you like to do?")
        print("  1. reinitialize — update config, keep custom skills")
        print("  2. upgrade skills — same as codi upgrade")
        print("  3. cancel")
        choice = ask("\nChoice (1/2/3): ")
        if choice == "1":
            scenario = "reinit"
        elif choice == "2":
            orig = os.getcwd()
            os.chdir(project_path)
            cmd_upgrade([])
            os.chdir(orig)
            return
        else:
            print("Cancelled.")
            return
    elif project_path.exists() and (project_path / ".git").exists():
        scenario = "existing-git"
        print(f"\nExisting git repo detected. Adding Codi to: {project_path}")
    elif project_path.exists() and any(project_path.iterdir()):
        scenario = "existing-code"
        print(f"\nExisting project detected. Adding Codi to: {project_path}")
    else:
        scenario = "new"
        project_path.mkdir(parents=True, exist_ok=True)
        print(f"\nCreating new project: {project_name}")

    # Setup questions
    print()
    language = ""
    description = ""
    blank = False

    detected = detect_language(project_path)
    if detected:
        confirm = ask(f"Detected {detected} — is that right? (Y/n): ")
        language = detected if confirm.lower() not in ("n", "no") else ask("Language/framework: ")
    else:
        fresh = ask("No language detected. Starting fresh? (Y/n): ")
        if fresh.lower() in ("n", "no"):
            language = ask("Language/framework: ")
        else:
            blank = True
            language = "not yet determined"
            description = ask("What are you building? (brief description): ")

    defaults = language_defaults(language)
    test_cmd = lint_cmd = pkg_mgr = ""

    if not blank:
        inp = ask(f"Test command ({defaults['test']}): ")
        test_cmd = inp or defaults["test"]
        inp = ask(f"Lint command ({defaults['lint']}): ")
        lint_cmd = inp or defaults["lint"]
        inp = ask(f"Package manager ({defaults['pkg']}): ")
        pkg_mgr = inp or defaults["pkg"]

    gh_user = get_gh_username()
    if gh_user:
        inp = ask(f"GitHub username ({gh_user}): ")
        gh_user = inp or gh_user
    else:
        gh_user = ask("GitHub username: ")

    create_repo = ask("Create a GitHub repo? (Y/n): ").lower() not in ("n", "no")
    github_url = "local"
    visibility = "private"
    if create_repo:
        vis = ask("  Visibility — 1. private  2. public  (1): ")
        visibility = "public" if vis == "2" else "private"

    uses_env = ask("Does this project use a .env file? (y/N): ")
    uses_env_val = "yes" if uses_env.lower() in ("y", "yes") else "no"
    env_keys = ""
    if uses_env_val == "yes":
        env_keys = ask("Required .env keys (comma separated): ")

    print("\nDefault workflow?")
    print("  1. commit straight to main")
    print("  2. use branches")
    print("  3. use branches and PRs")
    wf = ask("Choice (1/2/3): ")
    workflow = {"1": "main", "2": "branch", "3": "branch+pr"}.get(wf, "branch")

    strategy = "simple"
    if workflow != "main":
        print("\nBranching strategy?")
        print("  1. simple — feature branches off main (default)")
        print("  2. trunk  — short-lived branches, fast moving")
        st = ask("Choice (1/2): ")
        strategy = "trunk" if st == "2" else "simple"

    print()
    inp = ask("Patch bumps for (bug fixes, typos): ")
    patch_def = inp or "bug fixes, typos"
    inp = ask("Minor bumps for (new features): ")
    minor_def = inp or "new features"
    inp = ask("Major bumps for (breaking changes): ")
    major_def = inp or "breaking changes"

    print("\nSetting up your project...\n")

    # Scaffold
    skills_version = scaffold_project(
        project_path, project_name, language, test_cmd, lint_cmd, pkg_mgr,
        github_url, gh_user, workflow, strategy, uses_env_val, env_keys,
        patch_def, minor_def, major_def, description,
    )

    os.chdir(project_path)

    # Git init if needed
    if scenario not in ("existing-git", "reinit"):
        run(["git", "init"])
        run(["git", "branch", "-M", "main"])
        print("  initialized git")

    # Initial commit
    run(["git", "add", "."])
    run(["git", "commit", "-m", "chore: initialize project with Codi"])
    print("  initial commit")

    # Tag v0.0.0
    run(["git", "tag", "-a", "v0.0.0", "-m", "v0.0.0 — initial"])
    print("  tagged v0.0.0")

    # GitHub repo
    if create_repo:
        result = run(
            ["gh", "repo", "create", project_name, f"--{visibility}",
             "--source=.", "--remote=origin", "--push"],
            capture_output=True, text=True,
        )
        if result.returncode == 0:
            github_url = f"https://github.com/{gh_user}/{project_name}"
            print("  created GitHub repo")
            # Update CLAUDE.md and .claude/README.md with real URL
            for f in [".claude/CLAUDE.md", ".claude/README.md"]:
                p = Path(f)
                content = p.read_text(encoding="utf-8")
                content = content.replace("local", github_url, 1)
                write_file(p, content)
        elif "already exists" in result.stderr:
            print("  GitHub repo already exists. Adding as remote...")
            run(["git", "remote", "add", "origin",
                 f"https://github.com/{gh_user}/{project_name}"])
            run(["git", "push", "-u", "origin", "main", "--follow-tags"])
            github_url = f"https://github.com/{gh_user}/{project_name}"
        else:
            print(f"  Warning: could not create GitHub repo.")
            print("  You can create it manually later.")

    # Offer branch protection
    if workflow == "branch+pr" and github_url != "local":
        protect = ask("\nEnable branch protection on main? Requires PRs before merging. (y/N): ")
        if protect.lower() in ("y", "yes"):
            owner_repo = github_url.replace("https://github.com/", "")
            run([
                "gh", "api", "-X", "PUT",
                f"repos/{owner_repo}/branches/main/protection",
                "--input", "-",
            ], input=json.dumps({
                "required_status_checks": None,
                "enforce_admins": False,
                "required_pull_request_reviews": {
                    "required_approving_review_count": 1
                },
                "restrictions": None,
            }), text=True)
            print("  branch protection enabled")

    # Register
    register_project(project_name, project_path, github_url, language,
                     workflow, strategy, skills_version)
    print("  registered in Codi")

    print(f"\n{'━' * 42}\n")
    print(f"{project_name} is ready.")
    print(f"\nOpen Claude Code and start building:")
    print(f"  cd {project_path}")
    print(f"  claude\n")
    print(f"{'━' * 42}\n")


def cmd_clone(args: list) -> None:
    """codi clone <github-url>"""

    github_url = args[0] if args else ask("GitHub repo URL: ")

    # Validate and normalise URL
    if not re.match(r"^https://github\.com/[^/]+/[^/]+(?:\.git)?/?$", github_url):
        print("Error: invalid GitHub URL.")
        print("Expected: https://github.com/username/repo")
        sys.exit(1)
    github_url = github_url.rstrip("/").removesuffix(".git")
    repo_name = github_url.split("/")[-1]
    target_path = CODI_PROJECTS / repo_name

    if target_path.exists():
        print(f"Error: {repo_name} already exists in codi/projects/")
        print(f"Use: codi init --path {target_path}")
        sys.exit(1)

    print(f"\nCloning {github_url}...\n")
    result = run(["gh", "repo", "clone", github_url, str(target_path)],
                 capture_output=False)
    if result.returncode != 0:
        print("\nError: could not clone repository.")
        print("Check the URL and your GitHub authentication.")
        sys.exit(1)

    print(f"  cloned to {target_path}")
    os.chdir(target_path)

    # Existing .claude?
    if Path(".claude").exists():
        print("\nThis repo already has Codi configured.\n")
        print("  1. use as-is — register and open")
        print("  2. reinitialize — answer setup questions again")
        print("  3. cancel")
        choice = ask("\nChoice (1/2/3): ")
        if choice == "1":
            language = read_claude_md_value("Language")
            workflow = read_claude_md_value("Mode")
            strategy = read_claude_md_value("Strategy")
            sv = "1.0.0"
            skill_file = Path(".claude/skills/core/git-github/SKILL.md")
            if skill_file.exists():
                sv = parse_version(skill_file.read_text(encoding="utf-8"))
            register_project(repo_name, target_path, github_url, language,
                             workflow, strategy, sv)
            print(f"\n{repo_name} is ready. Run: cd {target_path} && claude\n")
            print("Note: run 'codi upgrade' to get latest core skills.")
            return
        elif choice == "3":
            shutil.rmtree(target_path, onerror=remove_readonly)
            print("Cancelled.")
            return
        else:
            shutil.rmtree(Path(".claude"), onerror=remove_readonly)

    # Setup questions — same flow as init
    print()
    detected = detect_language(target_path)
    language = ""
    blank = False
    description = ""

    if detected:
        confirm = ask(f"Detected {detected} — is that right? (Y/n): ")
        language = detected if confirm.lower() not in ("n", "no") else ask("Language/framework: ")
    else:
        fresh = ask("No language detected. Starting fresh? (Y/n): ")
        if fresh.lower() in ("n", "no"):
            language = ask("Language/framework: ")
        else:
            blank = True
            language = "not yet determined"
            description = ask("What are you building? (brief description): ")

    defaults = language_defaults(language)
    test_cmd = lint_cmd = pkg_mgr = ""
    if not blank:
        inp = ask(f"Test command ({defaults['test']}): ")
        test_cmd = inp or defaults["test"]
        inp = ask(f"Lint command ({defaults['lint']}): ")
        lint_cmd = inp or defaults["lint"]
        inp = ask(f"Package manager ({defaults['pkg']}): ")
        pkg_mgr = inp or defaults["pkg"]

    gh_user = get_gh_username()
    if gh_user:
        inp = ask(f"GitHub username ({gh_user}): ")
        gh_user = inp or gh_user
    else:
        gh_user = ask("GitHub username: ")

    uses_env = ask("Does this project use a .env file? (y/N): ")
    uses_env_val = "yes" if uses_env.lower() in ("y", "yes") else "no"
    env_keys = ""
    if uses_env_val == "yes":
        env_keys = ask("Required .env keys (comma separated): ")

    print("\nDefault workflow?")
    print("  1. commit straight to main")
    print("  2. use branches")
    print("  3. use branches and PRs")
    wf = ask("Choice (1/2/3): ")
    workflow = {"1": "main", "2": "branch", "3": "branch+pr"}.get(wf, "branch")

    strategy = "simple"
    if workflow != "main":
        st = ask("Branching strategy — 1. simple  2. trunk  (1): ")
        strategy = "trunk" if st == "2" else "simple"

    inp = ask("\nPatch bumps for (bug fixes, typos): ")
    patch_def = inp or "bug fixes, typos"
    inp = ask("Minor bumps for (new features): ")
    minor_def = inp or "new features"
    inp = ask("Major bumps for (breaking changes): ")
    major_def = inp or "breaking changes"

    print("\nAdding Codi...\n")
    skills_version = scaffold_project(
        target_path, repo_name, language, test_cmd, lint_cmd, pkg_mgr,
        github_url, gh_user, workflow, strategy, uses_env_val, env_keys,
        patch_def, minor_def, major_def, description,
    )

    # Tag v0.0.0 if no tags exist
    result = run(["git", "tag", "-l"], capture_output=True, text=True)
    if not result.stdout.strip():
        run(["git", "tag", "-a", "v0.0.0", "-m", "v0.0.0 — initial"])

    run(["git", "add", "."])
    run(["git", "commit", "-m", "chore: add Codi to project"])
    run(["git", "push", "--follow-tags"])
    print("  committed and pushed")

    register_project(repo_name, target_path, github_url, language,
                     workflow, strategy, skills_version)
    print("  registered in Codi")

    print(f"\n{'━' * 42}\n")
    print(f"{repo_name} is ready.")
    print(f"\n  cd {target_path}")
    print(f"  claude\n")
    print(f"{'━' * 42}\n")


def cmd_list(args: list) -> None:
    """codi list — show all registered projects."""
    registry = load_registry()
    if not registry["projects"]:
        print("\nNo projects registered yet.")
        print("Run: codi init <project-name>\n")
        return
    print()
    print(f"{'Name':<22} {'Language':<12} {'Workflow':<12} {'Skills':<8} Path")
    print("─" * 80)
    for p in registry["projects"]:
        print(
            f"{truncate(p['name'], 22):<22} "
            f"{truncate(p.get('language', '?'), 12):<12} "
            f"{truncate(p.get('workflow', '?'), 12):<12} "
            f"{truncate(p.get('skills_version', '?'), 8):<8} "
            f"{p['path']}"
        )
    print()


def cmd_switch_path(args: list) -> None:
    """codi switch-path <name> — print project path for shell function."""
    if not args:
        sys.exit(1)
    name = args[0]
    registry = load_registry()
    for project in registry["projects"]:
        if project["name"] == name:
            print(project["path"])
            sys.exit(0)
    sys.exit(1)


def cmd_status(args: list) -> None:
    """codi status — show current project state."""
    require_project()
    name = read_claude_md_value("Name")
    language = read_claude_md_value("Language")
    workflow = read_claude_md_value("Mode")
    strategy = read_claude_md_value("Strategy")

    branch_result = run(["git", "branch", "--show-current"],
                        capture_output=True, text=True)
    branch = branch_result.stdout.strip() or "unknown"

    log_result = run(["git", "log", "--oneline", "-1"],
                     capture_output=True, text=True)
    last = log_result.stdout.strip() or "no commits yet"

    sv = "unknown"
    skill_file = Path(".claude/skills/core/git-github/SKILL.md")
    if skill_file.exists():
        sv = parse_version(skill_file.read_text(encoding="utf-8"))

    core_count = len(list(Path(".claude/skills/core").glob("*/SKILL.md")))
    custom_count = len(list(Path(".claude/skills/custom").glob("*/SKILL.md")))

    print(f"\n{'━' * 44}\n")
    print(f"  Project:   {name}")
    print(f"  Language:  {language}")
    print(f"  Branch:    {branch}")
    print(f"  Workflow:  {workflow} ({strategy})")
    print(f"  Skills:    {core_count} core, {custom_count} custom  (v{sv})")
    print(f"  Last:      {last}")
    print(f"\n{'━' * 44}\n")

    update_last_active(name)


def cmd_log(args: list) -> None:
    """codi log — show Codi action history."""
    require_project()
    name = read_claude_md_value("Name")
    prefixes = ("feat", "fix", "chore", "docs", "refactor",
                "test", "revert", "perf", "style", "ci")
    pattern = re.compile(r"^[a-f0-9]+ \S+ (" + "|".join(prefixes) + r")[\(:]")

    result = run(
        ["git", "log", "--no-merges",
         "--format=%h %as %s",
         "--date=short"],
        capture_output=True, text=True,
    )

    print(f"\nCodi history — {name}\n")
    found = False
    for line in result.stdout.splitlines():
        if pattern.match(line):
            print(f"  {line}")
            found = True
    if not found:
        print("  No Codi commits yet.")
    print()

    update_last_active(name)


def cmd_upgrade(args: list) -> None:
    """codi upgrade — update core skills from GitHub."""
    import urllib.request
    import urllib.error

    require_project()
    name = read_claude_md_value("Name")

    manifest_url = f"{GITHUB_RAW}/skills/skills-manifest.json"
    print("\nFetching skills manifest from GitHub...\n")
    try:
        with urllib.request.urlopen(manifest_url) as r:
            manifest = json.loads(r.read().decode("utf-8"))
    except urllib.error.URLError as e:
        print(f"Error: could not reach GitHub. {e}")
        sys.exit(1)

    skills_dir = Path(".claude/skills/core")
    updated = []
    failed = []

    for skill in manifest["skills"]:
        skill_name = skill["name"]
        skill_dir = skills_dir / skill_name
        skill_dir.mkdir(parents=True, exist_ok=True)
        for filename in skill["files"]:
            url = f"{GITHUB_RAW}/skills/core/{skill_name}/{filename}"
            dest = skill_dir / filename
            try:
                with urllib.request.urlopen(url) as r:
                    new_content = r.read().decode("utf-8")
                old_content = dest.read_text(encoding="utf-8") if dest.exists() else ""
                if new_content != old_content:
                    write_file(dest, new_content)
                    if filename == "SKILL.md":
                        old_v = parse_version(old_content)
                        new_v = parse_version(new_content)
                        print(f"  updated  {skill_name}/SKILL.md  {old_v} → {new_v}")
                        updated.append((skill_name, new_v))
                    else:
                        print(f"  updated  {skill_name}/{filename}")
                else:
                    if filename == "SKILL.md":
                        v = parse_version(new_content)
                        print(f"  current  {skill_name}  v{v}")
            except urllib.error.URLError as e:
                print(f"  failed   {skill_name}/{filename} — {e}")
                failed.append(f"{skill_name}/{filename}")

    # Update safeguards in CLAUDE.md
    safeguards_url = f"{GITHUB_RAW}/templates/safeguards.md"
    try:
        with urllib.request.urlopen(safeguards_url) as r:
            new_safeguards = r.read().decode("utf-8")
        claude_md_path = Path(".claude/CLAUDE.md")
        claude_content = claude_md_path.read_text(encoding="utf-8")
        updated_content = re.sub(
            r"(## Absolute rules\n).*?(\n## Project)",
            lambda m: m.group(1) + new_safeguards + m.group(2),
            claude_content,
            flags=re.DOTALL,
        )
        if updated_content != claude_content:
            write_file(claude_md_path, updated_content)
            print("  updated  CLAUDE.md safeguards")
        else:
            print("  current  CLAUDE.md safeguards")
            if updated_content == claude_content and "## Absolute rules" not in claude_content:
                print("  Warning: could not update safeguards in CLAUDE.md.")
                print("  Manually replace the ## Absolute rules section.")
    except urllib.error.URLError as e:
        print(f"  failed   templates/safeguards.md — {e}")

    # Warn about orphaned skills
    local_skills = {d.name for d in skills_dir.iterdir() if d.is_dir()}
    manifest_skills = {s["name"] for s in manifest["skills"]}
    orphaned = local_skills - manifest_skills
    if orphaned:
        print(f"\nNote: these skills are no longer in Codi core: {', '.join(orphaned)}")
        print("You can move them to .claude/skills/custom/ or remove them.")

    if failed:
        print(f"\nWarning: {len(failed)} file(s) could not be updated.")
        print("Check your internet connection and try again.")

    if not updated:
        print("\nAll skills are already up to date.")
        update_last_active(name)
        return

    # Find highest version
    all_versions = [v for _, v in updated]
    latest = max(all_versions, key=version_tuple)

    # Update registry
    registry = load_registry()
    for p in registry["projects"]:
        if p["name"] == name:
            p["skills_version"] = latest
            p["last_active"] = date.today().isoformat()
    save_registry(registry)

    print(f"\n{len(updated)} skill(s) updated. Project now at v{latest}")
    print("\nReview changes:")
    print("  git diff .claude/")
    print("\nCommit when ready:")
    print(f"  git add .claude/")
    print(f"  git commit -m \"chore: upgrade Codi core skills to v{latest}\"")
    print()


def cmd_remove(args: list) -> None:
    """codi remove — cleanly remove Codi from a project."""
    require_project()
    name = read_claude_md_value("Name")

    print(f"\nThis will remove Codi from {name}.\n")
    print("What will be removed:")
    print("  .claude/           all Codi configuration and skills")
    print("  .gitignore entries Codi-specific entries only")
    print()
    print("What will be kept:")
    print("  All your code, README.md, HISTORY.md,")
    print("  git history, GitHub repo, all releases")
    print()
    confirm = ask(f"Type the project name to confirm: ")
    if confirm != name:
        print("Name did not match. Cancelled.")
        return

    print()
    shutil.rmtree(".claude", onerror=remove_readonly)
    print("  removed .claude/")

    # Clean Codi-specific .gitignore entries
    gitignore_path = Path(".gitignore")
    if gitignore_path.exists():
        content = gitignore_path.read_text(encoding="utf-8")
        content = re.sub(r"\n# Secrets\n\.env\n", "\n", content)
        content = re.sub(
            r"\n# Claude Code personal files\n\.claude/CLAUDE\.local\.md\n\.claude/settings\.local\.json\n",
            "\n",
            content,
        )
        write_file(gitignore_path, content)
        print("  cleaned .gitignore")

    # Remove from registry
    registry = load_registry()
    registry["projects"] = [p for p in registry["projects"] if p["name"] != name]
    registry["updated"] = date.today().isoformat()
    save_registry(registry)
    print("  removed from Codi registry")

    # Commit and push
    run(["git", "add", "."])
    run(["git", "commit", "-m",
         "chore: remove Codi — project continues independently"])
    print("  committed removal")

    remote = run(["git", "remote", "get-url", "origin"],
                 capture_output=True, text=True)
    if remote.returncode == 0:
        run(["git", "push"])
        print("  pushed to GitHub")

    print(f"\n{'━' * 44}\n")
    print(f"{name} is now independent.")
    print("Your code, history, and GitHub repo are intact.")
    print()
    print("To continue developing manually:")
    print("  git checkout -b feature/my-feature")
    print("  git add . && git commit -m 'your message'")
    print("  git push")
    print(f"\n{'━' * 44}\n")


# ---------------------------------------------------------------------------
# Help
# ---------------------------------------------------------------------------

def print_help() -> None:
    print(f"""
Codi v{get_codi_version()} — autonomous developer agent

Usage:
  codi init <name>             create a new project
  codi init --path <path>      add Codi to existing project
  codi clone <github-url>      bring in a remote repo
  codi list                    show all registered projects
  codi switch <name>           jump to a project
  codi status                  current project state
  codi log                     Codi action history
  codi upgrade                 update core skills
  codi remove                  remove Codi from this project
""")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    if not CODI_REGISTRY.parent.exists():
        CODI_REGISTRY.parent.mkdir(parents=True, exist_ok=True)

    if len(sys.argv) < 2:
        print_help()
        sys.exit(0)

    cmd = sys.argv[1]
    args = sys.argv[2:]

    dispatch = {
        "init":        cmd_init,
        "clone":       cmd_clone,
        "list":        cmd_list,
        "switch-path": cmd_switch_path,
        "status":      cmd_status,
        "log":         cmd_log,
        "upgrade":     cmd_upgrade,
        "remove":      cmd_remove,
    }

    if cmd not in dispatch:
        print(f"Unknown command: {cmd}")
        print_help()
        sys.exit(1)

    dispatch[cmd](args)


if __name__ == "__main__":
    main()
