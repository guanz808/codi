# Codi install script — Windows PowerShell

$ErrorActionPreference = "Stop"
$CODI_HOME = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host ""
Write-Host "Installing Codi from $CODI_HOME"
Write-Host ""

# ---------------------------------------------------------------------------
# 1. Execution policy
# ---------------------------------------------------------------------------
$policy = Get-ExecutionPolicy -Scope CurrentUser
if ($policy -eq 'Restricted' -or $policy -eq 'Undefined') {
    Write-Host "PowerShell execution policy is: $policy"
    Write-Host "Setting to RemoteSigned for current user..."
    try {
        Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned -Force
        Write-Host "  Execution policy updated."
    } catch {
        Write-Host "  Could not update execution policy."
        Write-Host "  This may be blocked by your organisation's Group Policy."
        Write-Host ""
        Write-Host "  Ask your IT administrator to allow RemoteSigned scripts, or run:"
        Write-Host "  Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned"
        exit 1
    }
}

# ---------------------------------------------------------------------------
# 2. Claude Code — hard blocker
# ---------------------------------------------------------------------------
Write-Host "Checking prerequisites..."
Write-Host ""

if (-not (Get-Command claude -ErrorAction SilentlyContinue)) {
    Write-Host "  x Claude Code not found"
    Write-Host ""
    Write-Host "Install Claude Code first:"
    Write-Host "  https://claude.ai/code"
    Write-Host ""
    exit 1
}
Write-Host "  v Claude Code"

# ---------------------------------------------------------------------------
# 3. Python 3.8+
# ---------------------------------------------------------------------------
$PYTHON = $null
foreach ($cmd in @('python3', 'python')) {
    if (Get-Command $cmd -ErrorAction SilentlyContinue) {
        $ver = & $cmd -c "import sys; print(sys.version_info.major)" 2>$null
        if ($ver -eq '3') { $PYTHON = $cmd; break }
    }
}

if (-not $PYTHON) {
    Write-Host "  x Python 3 not found — attempting install..."
    try {
        $pyUrl = "https://www.python.org/ftp/python/3.12.0/python-3.12.0-amd64.exe"
        $installer = "$env:TEMP\python-installer.exe"
        Invoke-WebRequest -Uri $pyUrl -OutFile $installer
        Start-Process $installer -Args "/quiet InstallAllUsers=0 PrependPath=1" -Wait
        Remove-Item $installer -Force
        $PYTHON = "python"
        Write-Host "  Python 3 installed"
    } catch {
        Write-Host "  Could not auto-install Python 3."
        Write-Host "  Install manually: https://www.python.org/downloads"
        exit 1
    }
}

# Version check
$pyVer = & $PYTHON -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
$parts = $pyVer.Split('.')
if ([int]$parts[0] -lt 3 -or ([int]$parts[0] -eq 3 -and [int]$parts[1] -lt 8)) {
    Write-Host "  x Python $pyVer found but 3.8+ required"
    Write-Host "  Upgrade: https://www.python.org/downloads"
    exit 1
}
Write-Host "  v Python $pyVer"

# ---------------------------------------------------------------------------
# 4. git
# ---------------------------------------------------------------------------
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "  x git not found — attempting install..."
    try {
        $gitUrl = "https://github.com/git-for-windows/git/releases/download/v2.45.0.windows.1/Git-2.45.0-64-bit.exe"
        $installer = "$env:TEMP\git-installer.exe"
        Invoke-WebRequest -Uri $gitUrl -OutFile $installer
        Start-Process $installer -Args "/VERYSILENT /NORESTART" -Wait
        Remove-Item $installer -Force
        Write-Host "  git installed"
    } catch {
        Write-Host "  Could not auto-install git."
        Write-Host "  Install manually: https://git-scm.com/download/win"
        exit 1
    }
}
Write-Host "  v git"

# ---------------------------------------------------------------------------
# 5. gh (GitHub CLI)
# ---------------------------------------------------------------------------
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Write-Host "  x gh not found — attempting install..."
    try {
        $ghUrl = "https://github.com/cli/cli/releases/latest/download/gh_windows_amd64.msi"
        $installer = "$env:TEMP\gh-installer.msi"
        Invoke-WebRequest -Uri $ghUrl -OutFile $installer
        Start-Process msiexec -Args "/i `"$installer`" /quiet" -Wait
        Remove-Item $installer -Force
        Write-Host "  gh installed"
    } catch {
        Write-Host "  Could not auto-install gh."
        Write-Host "  Install manually: https://cli.github.com"
        exit 1
    }
}
Write-Host "  v gh"

# ---------------------------------------------------------------------------
# 6. GitHub auth
# ---------------------------------------------------------------------------
Write-Host ""
$authCheck = & gh auth status 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "GitHub authentication required."
    & gh auth login
    $authCheck = & gh auth status 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "Warning: GitHub authentication failed."
        Write-Host "You can authenticate later: gh auth login"
        Write-Host "Some codi commands require GitHub authentication."
    }
} else {
    Write-Host "  v gh authenticated"
}

# ---------------------------------------------------------------------------
# 7. PowerShell profile — PATH and codi function
# ---------------------------------------------------------------------------
Write-Host ""

if (-not (Test-Path $PROFILE)) {
    Write-Host "  Creating PowerShell profile..."
    New-Item -Path $PROFILE -ItemType File -Force | Out-Null
}

$profileContent = Get-Content $PROFILE -Raw -ErrorAction SilentlyContinue
if (-not $profileContent) { $profileContent = "" }

if ($profileContent -notmatch [regex]::Escape($CODI_HOME)) {
    $codiBlock = @"

# Codi
`$env:PATH += ";$CODI_HOME\bin"
`$env:CODI_HOME = "$CODI_HOME"

# Codi switch function
function codi {
    param(
        [string]`$Command,
        [Parameter(ValueFromRemainingArguments=`$true)]
        [string[]]`$Rest
    )
    if (`$Command -eq 'switch' -and `$Rest.Count -gt 0) {
        `$dir = & "$PYTHON" "$CODI_HOME\bin\codi.py" switch-path `$Rest[0] 2>`$null
        if (`$dir -and (Test-Path `$dir)) {
            Set-Location `$dir
            claude
        } else {
            Write-Host "Project '`$(`$Rest[0])' not found. Run: codi list"
        }
    } else {
        & "$PYTHON" "$CODI_HOME\bin\codi.py" `$Command `$Rest
    }
}
"@
    Add-Content $PROFILE $codiBlock
    Write-Host "  wrote codi function to $PROFILE"
}

# ---------------------------------------------------------------------------
# Done
# ---------------------------------------------------------------------------
Write-Host ""
Write-Host "================================================================"
Write-Host ""
Write-Host "Codi is installed."
Write-Host ""
Write-Host "Restart PowerShell or run:"
Write-Host "  . `$PROFILE"
Write-Host ""
Write-Host "Then start a new project:"
Write-Host "  codi init my-project"
Write-Host ""
Write-Host "================================================================"
Write-Host ""
