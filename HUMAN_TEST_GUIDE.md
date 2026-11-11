# Human Test Guide — Trading Firm

**Quickstart:** One command to boot, seed, and verify the paper-trading firm.

---

## Single Launch Command (Windows)

```powershell
cd C:\Users\cblac\TradingOrg
.\scripts\start-firm.ps1
```

This will:
1. Create `.env` from `.env.firm.example` if missing
2. Install deps into `.venv` if absent
3. Run all firm tests
4. Start the FastAPI server on an open port
5. Print the dashboard URL

---

## Access the Dashboard

| URL | Purpose |
|-----|---------|
| http://localhost:8000 | Web UI (Firm tab) |
| http://localhost:8000/api/health | Health check |
| http://localhost:8000/api/firm/config | Config view |
| http://localhost:8000/api/firm/regime | Current regime |
| http://localhost:8000/api/firm/scheduler | Scheduler status |

---

## 3-Minute Test Walkthrough

### Step 1: Verify Tests Pass
```powershell
cd C:\Users\cblac\TradingOrg
.venv\Scripts\python.exe -m pytest tests\test_firm*.py -q
# Expect: 69 passed
```

### Step 2: Check Paper-Only Mode
```powershell
.venv\Scripts\python.exe -c "from firm.config import FIRM_CONFIG; print(FIRM_CONFIG.can_auto_execute())"
# Expect: False (insufficient paper days)
```

### Step 3: View Regime & Signals
```powershell
.venv\Scripts\python.exe -c "
from firm.universe.regime import detect_regime
from firm.storage.db import FirmDB
r = detect_regime()
db = FirmDB()
print(f'Regime: {r.label} (mult={r.multiplier})')
print(f'Fused signals: {len(db.list_fused_signals(5))}')
"
```

### Step 4: Start Scheduler
```powershell
# From another terminal
.venv\Scripts\python.exe -c "from firm.service import serve; serve()"
# Or use the web UI: Firm tab → Scheduler Control → Start
```

### Step 5: Trigger Manual Screen
```powershell
# Via API
Invoke-RestMethod -Uri 'http://localhost:8000/api/firm/screen?top_n=5' -Method GET | ConvertTo-Json

# Or via web UI: Firm tab → Screener → Run Screen
```

---

## Sample Credentials (Local Only)

No real credentials needed for local testing. The system uses:
- **Alpaca:** Paper mode by default; keys from `.env` if present
- **LLM:** Falls back to mock when keys are absent
- **Database:** SQLite at `~\.tradingagents\firm\firm.db`

---

## Merge or Reset

### Merge Working Branch
```powershell
git checkout main
git merge firm-on-upstream
```

### Reset Demo State
```powershell
Remove-Item -Recurse -Force "$env:USERPROFILE\.tradingagents\firm"
# Re-run start-firm.ps1 to re-seed
```

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| Port 8000 already in use | Kill process: `taskkill /F /PID <pid>` |
| No tickers from screener | Regime is bear (SPY below 20-SMA); wait for market recovery |
| Kill-switch triggered | Check `~/.tradingagents/firm/firm.db` kill_switch_events table |
| Tests fail with import error | Run `git checkout main -- tradingagents/` to restore upstream files |
