# Codi — PowerShell wrapper for Windows
# Detects python3 or python, verifies Python 3, then delegates to codi.py

$SCRIPT_DIR = Split-Path -Parent $MyInvocation.MyCommand.Path
$env:CODI_HOME = Split-Path -Parent $SCRIPT_DIR

# Sanity check
if (-not (Test-Path "$env:CODI_HOME\VERSION")) {
    Write-Host "Error: Codi installation not found at $env:CODI_HOME"
    Write-Host "Run install.ps1 to set up Codi."
    exit 1
}

# Detect Python 3
$PYTHON = $null
foreach ($cmd in @('python3', 'python')) {
    if (Get-Command $cmd -ErrorAction SilentlyContinue) {
        $ver = & $cmd -c "import sys; print(sys.version_info.major)" 2>$null
        if ($ver -eq '3') {
            $PYTHON = $cmd
            break
        }
    }
}

if (-not $PYTHON) {
    Write-Host "Error: Python 3 not found."
    Write-Host "Install Python 3: https://www.python.org/downloads"
    exit 1
}

& $PYTHON "$env:CODI_HOME\bin\codi.py" $args
