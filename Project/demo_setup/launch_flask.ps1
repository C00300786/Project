# Launch Flask with BASE_URL environment variable set
# This script is called by setup_demo.ps1 to ensure proper environment configuration

param(
    [string]$ProjectPath = (Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)),
    [string]$NgrokUrl = "http://localhost:5000",
    [string]$VenvPath = (Join-Path $ProjectPath ".venv")
)

# Set environment variable for ngrok URL
$env:BASE_URL = $NgrokUrl

# Navigate to project directory
Set-Location $ProjectPath

# Activate virtual environment
$ActivateScript = Join-Path $VenvPath "Scripts\Activate.ps1"
if (Test-Path $ActivateScript) {
    & $ActivateScript
} else {
    Write-Host "[WARNING] Virtual environment not found at $VenvPath" -ForegroundColor Yellow
}

# Start Flask
Write-Host "[FLASK] Starting Flask app..." -ForegroundColor Cyan
Write-Host "[FLASK] BASE_URL set to: $NgrokUrl" -ForegroundColor Green
python src/app.py
