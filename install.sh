#!/usr/bin/env bash
# Codi install script — Mac and Linux

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
CODI_HOME="$SCRIPT_DIR"

echo ""
echo "Installing Codi from $CODI_HOME"
echo ""

# ---------------------------------------------------------------------------
# 1. Claude Code — hard blocker
# ---------------------------------------------------------------------------
echo "Checking prerequisites..."
echo ""

if ! command -v claude >/dev/null 2>&1; then
  echo "  ✗ Claude Code not found"
  echo ""
  echo "Install Claude Code first:"
  echo "  https://claude.ai/code"
  echo ""
  exit 1
fi
echo "  ✓ Claude Code"

# ---------------------------------------------------------------------------
# 2. Python 3.8+
# ---------------------------------------------------------------------------
PYTHON=""
for cmd in python3 python; do
  if command -v "$cmd" >/dev/null 2>&1; then
    ver=$("$cmd" -c "import sys; print(sys.version_info.major)" 2>/dev/null)
    if [ "$ver" = "3" ]; then
      PYTHON="$cmd"
      break
    fi
  fi
done

if [ -z "$PYTHON" ]; then
  echo "  ✗ Python 3 not found — attempting install..."
  if command -v brew >/dev/null 2>&1; then
    brew install python3 && PYTHON=python3
  elif command -v apt >/dev/null 2>&1; then
    sudo apt install -y python3 && PYTHON=python3
  elif command -v dnf >/dev/null 2>&1; then
    sudo dnf install -y python3 && PYTHON=python3
  elif command -v yum >/dev/null 2>&1; then
    sudo yum install -y python3 && PYTHON=python3
  fi
  if [ -z "$PYTHON" ]; then
    echo "  Could not install Python 3 automatically."
    echo "  Install manually: https://www.python.org/downloads"
    exit 1
  fi
fi

# Version check
if ! $PYTHON -c "import sys; exit(0 if sys.version_info >= (3,8) else 1)" 2>/dev/null; then
  ver=$($PYTHON -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
  echo "  ✗ Python $ver found but 3.8+ required"
  echo "  Upgrade at: https://www.python.org/downloads"
  exit 1
fi
echo "  ✓ Python 3"

# ---------------------------------------------------------------------------
# 3. git
# ---------------------------------------------------------------------------
if ! command -v git >/dev/null 2>&1; then
  echo "  ✗ git not found — attempting install..."
  if command -v brew >/dev/null 2>&1; then
    brew install git
  elif command -v apt >/dev/null 2>&1; then
    sudo apt install -y git
  elif command -v dnf >/dev/null 2>&1; then
    sudo dnf install -y git
  elif command -v yum >/dev/null 2>&1; then
    sudo yum install -y git
  else
    echo "  Install manually: https://git-scm.com"
    exit 1
  fi
fi
echo "  ✓ git"

# ---------------------------------------------------------------------------
# 4. gh (GitHub CLI)
# ---------------------------------------------------------------------------
if ! command -v gh >/dev/null 2>&1; then
  echo "  ✗ gh not found — attempting install..."
  if command -v brew >/dev/null 2>&1; then
    brew install gh
  elif command -v apt >/dev/null 2>&1; then
    sudo apt install -y gh
  elif command -v dnf >/dev/null 2>&1; then
    sudo dnf install -y gh
  else
    echo "  Install manually: https://cli.github.com"
    exit 1
  fi
fi
echo "  ✓ gh"

# ---------------------------------------------------------------------------
# 5. jq (Mac/Linux only — Windows uses PowerShell native JSON)
# ---------------------------------------------------------------------------
if ! command -v jq >/dev/null 2>&1; then
  echo "  ✗ jq not found — attempting install..."
  if command -v brew >/dev/null 2>&1; then
    brew install jq
  elif command -v apt >/dev/null 2>&1; then
    sudo apt install -y jq
  elif command -v dnf >/dev/null 2>&1; then
    sudo dnf install -y jq
  else
    echo "  Install manually: https://jqlang.github.io/jq/download"
    echo "  (jq is optional but useful for debugging registry.json)"
  fi
fi
if command -v jq >/dev/null 2>&1; then
  echo "  ✓ jq"
fi

# ---------------------------------------------------------------------------
# 6. GitHub auth
# ---------------------------------------------------------------------------
echo ""
if ! gh auth status >/dev/null 2>&1; then
  echo "GitHub authentication required."
  gh auth login
  if ! gh auth status >/dev/null 2>&1; then
    echo ""
    echo "Warning: GitHub authentication failed."
    echo "You can authenticate later: gh auth login"
    echo "Some codi commands require GitHub authentication."
  fi
else
  echo "  ✓ gh authenticated"
fi

# ---------------------------------------------------------------------------
# 7. Executable permissions
# ---------------------------------------------------------------------------
echo ""
chmod +x "$CODI_HOME/bin/codi"
chmod +x "$CODI_HOME/bin/codi.py"
echo "  set executable permissions"

# Preserve in git
if [ -d "$CODI_HOME/.git" ]; then
  git -C "$CODI_HOME" update-index --chmod=+x bin/codi bin/codi.py 2>/dev/null || true
fi

# ---------------------------------------------------------------------------
# 8. Shell config — PATH and codi() function
# ---------------------------------------------------------------------------
detect_shell_config() {
  if [ -n "$ZSH_VERSION" ] || [ "$SHELL" = "/bin/zsh" ] || [ "$SHELL" = "/usr/bin/zsh" ]; then
    echo "$HOME/.zshrc"
  elif [ -n "$BASH_VERSION" ] || [ "$SHELL" = "/bin/bash" ] || [ "$SHELL" = "/usr/bin/bash" ]; then
    echo "$HOME/.bashrc"
  elif [ -f "$HOME/.zshrc" ]; then
    echo "$HOME/.zshrc"
  elif [ -f "$HOME/.bashrc" ]; then
    echo "$HOME/.bashrc"
  else
    echo "$HOME/.bashrc"
  fi
}

SHELL_CONFIG=$(detect_shell_config)

# Add PATH if not already present
if ! grep -q "$CODI_HOME/bin" "$SHELL_CONFIG" 2>/dev/null; then
  {
    echo ""
    echo "# Codi"
    echo "export PATH=\"$CODI_HOME/bin:\$PATH\""
  } >> "$SHELL_CONFIG"
  echo "  added codi to PATH in $SHELL_CONFIG"
fi

# Write codi() shell function for switch command
if ! grep -q "codi()" "$SHELL_CONFIG" 2>/dev/null; then
  cat >> "$SHELL_CONFIG" << SHELL_FUNC

# Codi switch function
codi() {
  if [ "\$1" = "switch" ] && [ -n "\$2" ]; then
    dir=\$(python3 "$CODI_HOME/bin/codi.py" switch-path "\$2" 2>/dev/null)
    if [ -n "\$dir" ] && [ -d "\$dir" ]; then
      cd "\$dir" && claude
    else
      echo "Project '\$2' not found. Run: codi list"
    fi
  else
    "$CODI_HOME/bin/codi" "\$@"
  fi
}
SHELL_FUNC
  echo "  wrote codi() function to $SHELL_CONFIG"
fi

# ---------------------------------------------------------------------------
# Done
# ---------------------------------------------------------------------------
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Codi is installed."
echo ""
echo "Restart your terminal or run:"
echo "  source $SHELL_CONFIG"
echo ""
echo "Then start a new project:"
echo "  codi init my-project"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
