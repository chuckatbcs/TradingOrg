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

## Access the Unified Web App

| URL | Purpose |
|-----|---------|
| http://localhost:8050/ | Research UI (multi-agent ticker analysis) |
| http://localhost:8050/firm | Firm Dashboard (positions, screener, backtest, regime review) |
| http://localhost:8050/pipeline | 7-Stage Autonomous Trade Pipeline overview |
| http://localhost:8050/pipeline/discovery | Stage detail + live `/api/firm/settings` persistence |
| http://localhost:8050/docs/MODELS.md | Integrated Documentation Viewer (`?raw=1` for raw Markdown) |
| http://localhost:8050/api/health | Health check (`{"status":"ok"}`) |

*(Note: `start-firm.ps1` binds `8000` by default or next open port; active dev server runs on `http://localhost:8050` when `:8000` is occupied.)*

---

## Real-User Verification Checks ("Do X → Expect Y")

1. **Unified Navigation (`/` → `/firm` → `/pipeline` → `/docs/MODELS.md`):**
   - Open `http://localhost:8050/`, click **Firm Dashboard**, **Pipeline**, and **Docs** in the top header → expect zero white flash (`#06090e` shared dark theme), green **Online** status dot, and no horizontal scrollbar.
2. **Pipeline Settings Roundtrip (`/pipeline/discovery`):**
   - Open `http://localhost:8050/pipeline/discovery`, change **ADX Minimum** to `24`, click **Save Settings**, reload page → expect `24` persisted via `PATCH /api/firm/settings` (while `.env`-defined keys show `Locked by FIRM_... in .env`), then click **Reset to Defaults** → expect `20`.
3. **Safety Gate Immutability (`/pipeline/execution`):**
   - Open `http://localhost:8050/pipeline/execution` → expect `Trading Mode`, `Allow Live Auto-Execute`, `Min Paper Trading Days`, and `Require Positive Ablation` rendered disabled/env-locked so browser storage can never override live-trading guardrails.
4. **End-of-Day Regime Review (`/firm` or `/pipeline/reflection`):**
   - Click **Run Regime Review** → expect `POST /api/firm/review` to return current SPY regime (`BULL`/`CHOPPY`/`BEAR`) and persist new directive lesson(s) into `firm.db` (`Lessons & Insights` table updates immediately).
5. **Groq / Cloud `429` Rate-Limit Resilience & Resume (`/`):**
   - Under **Model settings → Preset**, select **Groq Free Budget - Market only (7K ITPM safe)** → expect `Market Analyst` only, debate/risk rounds = `1`, and compact tool-output budgeting. If a transient sub-minute `429` occurs, the worker automatically waits `ceil(retry_after) + 2s` and retries; if quota remains exhausted, the run enters **`paused`** (`Resume with selected models` enabled) with Groq-specific guidance rather than failing permanently.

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
