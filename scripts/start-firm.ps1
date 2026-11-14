#!/usr/bin/env pwsh
# Trading Firm — One-Command Launcher
# Usage: .\scripts\start-firm.ps1

param(
    [switch]$TestOnly,
    [switch]$NoBrowser,
    [int]$Port = 0,  # 0 = auto-select open port
    [string]$BindHost = "127.0.0.1"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path $PSScriptRoot -Parent
$Venv = Join-Path $Root ".venv"
$Python = Join-Path $Venv "Scripts\python.exe"
$EnvFile = Join-Path $Root ".env"
$EnvExample = Join-Path $Root ".env.firm.example"
$DbDir = Join-Path $env:USERPROFILE ".tradingagents\firm"

Write-Host "=== Trading Firm Launcher ===" -ForegroundColor Cyan
Write-Host ""

# 1. Ensure .env exists
if (-not (Test-Path $EnvFile)) {
    if (Test-Path $EnvExample) {
        Copy-Item $EnvExample $EnvFile
        Write-Host "[OK] Created .env from .env.firm.example" -ForegroundColor Green
    } else {
        New-Item -Path $EnvFile -ItemType File -Force | Out-Null
        Write-Host "[OK] Created empty .env" -ForegroundColor Green
    }
}

# 2. Ensure venv exists
if (-not (Test-Path $Python)) {
    Write-Host "[*] Creating virtual environment..." -ForegroundColor Yellow
    python -m venv $Venv
    & $Venv\Scripts\pip.exe install -q -e ".[firm,web,dev]"
    Write-Host "[OK] Virtual environment ready" -ForegroundColor Green
}

# 3. Run tests
Write-Host ""
Write-Host "[*] Running firm tests..." -ForegroundColor Yellow
$testFiles = Get-ChildItem "$Root/tests/test_firm*.py" | ForEach-Object { $_.FullName }
if ($testFiles.Count -eq 0) {
    Write-Host "[FAIL] No firm test files found in tests/" -ForegroundColor Red
    exit 1
}
& $Python -m pytest @testFiles -q
if ($LASTEXITCODE -ne 0) {
    Write-Host "[FAIL] Tests failed. Fix before proceeding." -ForegroundColor Red
    exit 1
}
Write-Host "[OK] All tests passed" -ForegroundColor Green

if ($TestOnly) {
    Write-Host ""
    Write-Host "Test-only mode. Exiting."
    exit 0
}

# 4. Find open port
if ($Port -eq 0) {
    $Port = 8000
    for ($attempt = 0; $attempt -lt 50; $attempt++) {
        $sock = New-Object System.Net.Sockets.TcpClient
        try {
            $connect = $sock.BeginConnect("localhost", $Port, $null, $null)
            $wait = $connect.AsyncWaitHandle.WaitOne(200)
            if (-not $wait -or $sock.Connected) {
                # Port in use, try next
                $Port++
            } else {
                # Port is free
                break
            }
        } catch {
            # Port is free
            break
        } finally {
            $sock.Close()
        }
    }
}

# 5. Ensure DB directory
New-Item -ItemType Directory -Path $DbDir -Force | Out-Null

# 6. Seed demo data
Write-Host "[*] Seeding demo data..." -ForegroundColor Yellow
& $Python -c @"
import sqlite3, os
from datetime import datetime, timedelta
from pathlib import Path
from firm.storage.db import FirmDB
db_path = Path(r'$($DbDir.Replace('\', '\\\\'))') / 'firm.db'
FirmDB(db_path=db_path)
conn = sqlite3.connect(str(db_path))
c = conn.cursor()
today = datetime.now().strftime('%Y-%m-%d')
# Insert sample fused signals only when table is empty
if c.execute('SELECT COUNT(*) FROM fused_signals').fetchone()[0] == 0:
    for i, ticker in enumerate(['AAPL', 'MSFT', 'NVDA']):
        c.execute('INSERT INTO fused_signals (run_id, ticker, trade_date, quant_pass, quant_score, llm_pass, llm_rating, llm_score, regime, regime_multiplier, fused_score, fused_pass, blockers, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
            (f'demo-{i}', ticker, today, 1, 75.0+i*5, 1, 'Buy', 0.8+i*0.05, 'bull', 1.0, 0.85+i*0.02, 1, '[]', datetime.now().isoformat()))
if c.execute('SELECT COUNT(*) FROM lessons').fetchone()[0] == 0:
    c.execute('INSERT INTO lessons (content, source, created_at) VALUES (?,?,?)',
        ('Demo lesson: bull regime active', 'seed', datetime.now().isoformat()))
conn.commit()
conn.close()
print('[OK] Demo data seeded')
"@

# 7. Start server
Write-Host ""
Write-Host "[*] Starting Trading Firm server on ${BindHost}:$Port..." -ForegroundColor Yellow
$proc = Start-Process -FilePath $Python -ArgumentList "-m", "uvicorn", "webapp.server:app", "--host", "$BindHost", "--port", "$Port", "--reload" -PassThru -WindowStyle Normal

Write-Host ""
Write-Host "=== Trading Firm Ready ===" -ForegroundColor Green
Write-Host "Dashboard: http://localhost:$Port" -ForegroundColor Cyan
Write-Host "Health:    http://localhost:$Port/api/health" -ForegroundColor Cyan
Write-Host "API Docs:  http://localhost:$Port/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow

# 8. Open browser (unless --NoBrowser)
if (-not $NoBrowser) {
    Start-Process "http://localhost:$Port"
}

# Wait for process
Wait-Process -Id $proc.Id
Write-Host "[INFO] Server stopped." -ForegroundColor Yellow
