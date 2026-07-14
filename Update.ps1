# UpdateVersion.ps1
# Runs the Python updater script for GameOS

# Get script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition

# Python script path
$PyScript = Join-Path $ScriptDir "UpdateVersion.py"

# Log file path
$LogFile = Join-Path $ScriptDir "output.log"

# Try python3 first, then python
$Python = "python"
if (Get-Command python3 -ErrorAction SilentlyContinue) {
    $Python = "python3"
}

Write-Host "Running UpdateVersion.py..."
Write-Host ""

# Execute Python script
& $Python $PyScript

# Show log output after run
Write-Host ""
Write-Host "===== Update Log ====="
if (Test-Path $LogFile) {
    Get-Content $LogFile | Write-Host
} else {
    Write-Host "No log file found."
}

Write-Host ""
Write-Host "Done."
