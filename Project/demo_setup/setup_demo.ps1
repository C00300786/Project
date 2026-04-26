# Demo Setup Script - Starts ngrok and Flask with proper configuration
# This simplifies the setup by running everything in visible windows

$ProjectPath = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$DemoSetupPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$LauncherScript = Join-Path $DemoSetupPath "launch_flask.ps1"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Phishing Simulator - Demo Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Start ngrok in a new visible window
Write-Host "[1/3] Starting ngrok in a new window..." -ForegroundColor Yellow
$NgrokWindow = Start-Process powershell -ArgumentList "-NoExit", "-Command", "ngrok http 5000" -WindowStyle Normal -PassThru
Write-Host "[OK] ngrok window opened (PID: $($NgrokWindow.Id))" -ForegroundColor Green
Start-Sleep -Seconds 4
Write-Host ""

# Step 2: Extract ngrok URL from API
Write-Host "[2/3] Retrieving ngrok URL..." -ForegroundColor Yellow
$NgrokUrl = $null
$Attempts = 0
$MaxAttempts = 15

while ($null -eq $NgrokUrl -and $Attempts -lt $MaxAttempts) {
    try {
        $Response = Invoke-WebRequest -Uri "http://localhost:4040/api/tunnels" -UseBasicParsing -ErrorAction Stop
        $Tunnels = $Response.Content | ConvertFrom-Json
        $NgrokUrl = $Tunnels.tunnels[0].public_url
        if ($NgrokUrl) {
            Write-Host "[OK] ngrok URL: $NgrokUrl" -ForegroundColor Green
        }
    }
    catch {
        $Attempts++
        if ($Attempts -lt $MaxAttempts) {
            Start-Sleep -Seconds 1
        }
    }
}

if ($null -eq $NgrokUrl) {
    Write-Host "[ERROR] Could not retrieve ngrok URL automatically" -ForegroundColor Red
    Write-Host "Please check the ngrok window for the URL and try again." -ForegroundColor Yellow
    exit 1
}
Write-Host ""

# Step 3: Start Flask in a new visible window with BASE_URL
Write-Host "[3/3] Starting Flask with ngrok URL..." -ForegroundColor Yellow
$FlaskWindow = Start-Process powershell -ArgumentList "-NoExit", "-File", "$LauncherScript", "-ProjectPath", "$ProjectPath", "-NgrokUrl", "$NgrokUrl" -WindowStyle Normal -PassThru
Write-Host "[OK] Flask window opened (PID: $($FlaskWindow.Id))" -ForegroundColor Green
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Demo Ready!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Access the application at:" -ForegroundColor Green
Write-Host "  $NgrokUrl" -ForegroundColor Cyan
Write-Host ""
Write-Host "Login credentials:" -ForegroundColor Green
Write-Host "  Username: pyro" -ForegroundColor White
Write-Host "  Password: admin" -ForegroundColor White
Write-Host ""
Write-Host "Two new terminal windows should be open:" -ForegroundColor Yellow
Write-Host "  1. ngrok (blue/colored window)" -ForegroundColor White
Write-Host "  2. Flask (black window with server output)" -ForegroundColor White
Write-Host ""
Write-Host "To stop:" -ForegroundColor Yellow
Write-Host "  Close the ngrok and Flask windows, or run:" -ForegroundColor White
Write-Host "  Stop-Process -ID $($NgrokWindow.Id)" -ForegroundColor White
Write-Host "  Stop-Process -ID $($FlaskWindow.Id)" -ForegroundColor White
Write-Host ""
Write-Host "TIP: Keep this window open to stop the demo easily" -ForegroundColor Cyan
