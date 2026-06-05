param(
    [int]$BackendPort = 8000,
    [int]$FrontendPort = 5300,
    [switch]$NoInstall,
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"

function Write-Info {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Cyan
}

function Write-Ok {
    param([string]$Message)
    Write-Host "[ OK ] $Message" -ForegroundColor Green
}

function Write-Warn {
    param([string]$Message)
    Write-Host "[WARN] $Message" -ForegroundColor Yellow
}

function Test-CommandExists {
    param([string]$Name)
    return [bool](Get-Command $Name -ErrorAction SilentlyContinue)
}

function Test-PortOpen {
    param([int]$Port)
    $connection = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue |
        Where-Object { $_.State -eq "Listen" } |
        Select-Object -First 1
    return [bool]$connection
}

function Wait-HttpOk {
    param(
        [string]$Url,
        [int]$TimeoutSeconds = 30
    )
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        try {
            $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 3
            if ($response.StatusCode -ge 200 -and $response.StatusCode -lt 500) {
                return $true
            }
        } catch {
            Start-Sleep -Milliseconds 700
        }
    }
    return $false
}

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$FrontendDir = Join-Path $Root "frontend"
$BackendLog = Join-Path $Root "backend.out.log"
$BackendErrLog = Join-Path $Root "backend.err.log"
$FrontendLog = Join-Path $Root "frontend.out.log"
$FrontendErrLog = Join-Path $Root "frontend.err.log"

Write-Host ""
Write-Host "=== ICS Report Agent Launcher ===" -ForegroundColor White
Write-Host ""

if (-not (Test-Path (Join-Path $Root "backend\main.py"))) {
    throw "backend\main.py was not found. Please run this script from the project root."
}
if (-not (Test-Path (Join-Path $FrontendDir "package.json"))) {
    throw "frontend\package.json was not found. Please check the frontend project."
}

if (-not (Test-CommandExists "python")) {
    throw "python was not found. Please install Python and add it to PATH."
}
if (-not (Test-CommandExists "npm")) {
    throw "npm was not found. Please install Node.js/npm and add it to PATH."
}

Write-Info "Project root: $Root"

if (-not $NoInstall) {
    Write-Info "Checking and installing backend dependencies..."
    Push-Location $Root
    try {
        python -m pip install -r requirements.txt
    } finally {
        Pop-Location
    }

    if (-not (Test-Path (Join-Path $FrontendDir "node_modules"))) {
        Write-Info "First run detected. Installing frontend dependencies..."
        Push-Location $FrontendDir
        try {
            npm install
        } finally {
            Pop-Location
        }
    } else {
        Write-Ok "Frontend dependencies already exist. Skipping npm install."
    }
} else {
    Write-Warn "-NoInstall was specified. Skipping dependency installation."
}

if (Test-PortOpen $BackendPort) {
    Write-Warn "Backend port $BackendPort is already in use. Assuming backend is running."
} else {
    Write-Info "Starting backend service: http://127.0.0.1:$BackendPort"
    Start-Process -FilePath "python" `
        -ArgumentList @("-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "$BackendPort") `
        -WorkingDirectory $Root `
        -RedirectStandardOutput $BackendLog `
        -RedirectStandardError $BackendErrLog `
        -WindowStyle Hidden
}

if (Test-PortOpen $FrontendPort) {
    Write-Warn "Frontend port $FrontendPort is already in use. Assuming frontend is running."
} else {
    Write-Info "Starting frontend service: http://127.0.0.1:$FrontendPort"
    Start-Process -FilePath "npm.cmd" `
        -ArgumentList @("run", "dev", "--", "--host", "127.0.0.1", "--port", "$FrontendPort") `
        -WorkingDirectory $FrontendDir `
        -RedirectStandardOutput $FrontendLog `
        -RedirectStandardError $FrontendErrLog `
        -WindowStyle Hidden
}

$BackendUrl = "http://127.0.0.1:$BackendPort/api/health"
$FrontendUrl = "http://127.0.0.1:$FrontendPort"

Write-Info "Waiting for services..."
$backendReady = Wait-HttpOk -Url $BackendUrl -TimeoutSeconds 30
$frontendReady = Wait-HttpOk -Url $FrontendUrl -TimeoutSeconds 45

if ($backendReady) {
    Write-Ok "Backend is ready: $BackendUrl"
} else {
    Write-Warn "Backend did not become ready in time. Check $BackendLog and $BackendErrLog"
}

if ($frontendReady) {
    Write-Ok "Frontend is ready: $FrontendUrl"
} else {
    Write-Warn "Frontend did not become ready in time. Check $FrontendLog and $FrontendErrLog"
}

if ($backendReady -and $frontendReady -and -not $NoBrowser) {
    Write-Info "Opening browser..."
    Start-Process $FrontendUrl
}

Write-Host ""
Write-Host "URLs:" -ForegroundColor White
Write-Host "  Frontend dashboard: $FrontendUrl"
Write-Host "  Backend API:        http://127.0.0.1:$BackendPort"
Write-Host ""
Write-Host "Log files:" -ForegroundColor White
Write-Host "  $BackendLog"
Write-Host "  $BackendErrLog"
Write-Host "  $FrontendLog"
Write-Host "  $FrontendErrLog"
Write-Host ""
Write-Host "Tip: to stop the services, end python.exe and node.exe in Task Manager, or stop the processes using these ports."
Write-Host ""
