# TradingOrg Firm Runbook

## Safety Layers for Live Execution (PKG-SEC-001)

### Guardrails Implemented

**Live Mode Guard**
- `live_mode()` returns False when no Alpaca keys OR paper_trading_days < 60
- `paper_trading_days_count()` reads firm.db executions table with status=filled and mode=paper
- Minimum paper days: 60 trading days before live execution allowed

**Ablation Flag Guard**  
- `ablation_positive()` reads firm.db lessons/reviewer ablation flag
- Requires positive ablation result before live execution allowed

**Fused Signal Guard**
- `fuse_signal` execution requires `quant_pass` AND `llm_high_confidence`
- Blocks on missing LLM model or insufficient rating score

**Risk Sizing Guard**
- `compute_order_qty` returns None if no ATR data available
- Requires valid ATR for position sizing calculation

**Auto-Execute Guard**
- `can_auto_execute` rejects if ABLATION flag negative OR FIRM_MIN_PAPER_DAYS not met
- Requires all guardrails to pass: paper days ≥ 60, positive ablation, valid credentials

### Environment Variables
- `FIRM_MIN_PAPER_DAYS=60` (default)
- `FIRM_REQUIRE_POSITIVE_ABLATION=true` (default)
- `FIRM_ALLOW_LIVE_AUTO_EXECUTE=false` (default, must be explicitly enabled)

### Verification Commands
```bash
# Check paper days count
python -c "from firm.config import paper_trading_days_count; print(f'Paper days: {paper_trading_days_count()}')"

# Check live mode status  
python -c "from firm.config import live_mode; print(f'Live mode allowed: {live_mode()}')"

# Check auto-execute eligibility
python -c "from firm.config import FIRM_CONFIG; r=FIRM_CONFIG.can_auto_execute(); print(f'Allowed: {r['allowed']}, Reason: {r.get('reason')}')"
```

### Blocking Reasons
1. `insufficient_paper_days` - Paper trading days < 60
2. `negative_ablation` - Ablation flag not positive
3. `missing_alpaca_credentials` - No Alpaca API keys configured
4. `live_mode_disabled` - `FIRM_ALLOW_LIVE_AUTO_EXECUTE` = false
5. `no_atr_data` - Risk sizing blocked without ATR
6. `missing_llm_model` - LLM gate blocked due to missing model
7. `insufficient_fusion_score` - Quant or LLM leg failed

## Windows Service Runbook (PKG-SVC-001)

This section documents how to register the persistent daily scheduling service
(`firm.service.serve`) and start it as a Windows service.

### Requirements

- Python 3.11+ with the `apscheduler` package installed (`pip install apscheduler`)
- A system account (local or Active Directory) that can run the scheduler

### 1) Review the default (scheduler disabled)

`firm/config.py` sets `scheduler_enabled = False` by default. The scheduler will
not run until it is explicitly enabled either in code or via the environment.

### 2) Configure the scheduler

Set the environment variable to enable the scheduler:

```cmd
setx FIRM_SCHEDULER_ENABLED true
```

Restart any process that reads `FIRM_SCHEDULER_ENABLED` after changing this value.

### 3) Install the Windows service

Use `sc.exe` (the Windows Service Control Manager) to install the service:

```cmd
sc create FirmScheduler binPath= "C:\Path\To\venv\Scripts\python.exe C:\Path\To\TradingOrg\firm\service.py" start= demand
```

Notes:
- The path to the Python interpreter and the script must be absolute.
- There must be a space after `= ` in each `sc create` argument.
- Use `start= demand` for interactive use, or `start= auto` for auto-start.

### 4) Create a service log file

The service writes logs to stdout/stderr. Redirect them to a file for easy
troubleshooting:

```cmd
sc failure FirScheduler reset= 86400 actions= restart/600000
```

Optionally set a custom log path by configuring a logging handler in the
service entrypoint.

### 5) Start the service

```cmd
net start FirmScheduler
```

### 6) Verify the service is running

```cmd
sc query FirmScheduler
```

Expected output shows `STATE: 4 RUNNING`.

### 7) Stop the service

```cmd
net stop FirmScheduler
```

### 8) Remove the service

```cmd
sc delete FirmScheduler
```

### 9) Manual status check (no service)

When run manually from a terminal, the scheduler prints its state and responds
to `Ctrl+C`:

```cmd
.venv\Scripts\python.exe -m firm.service serve
```

### 10) Scheduler state API

The `firm.service` module exposes three functions:

- `scheduler_state()` -> dict: returns `{"enabled", "running", "message"}`
- `start_scheduler_service()` -> bool: starts the scheduler, returns True on success
- `stop_scheduler_service()` -> bool: stops the scheduler, returns True on success

### 11) Graceful shutdown

The service handles `SIGINT` and `SIGTERM` and shuts down the APScheduler
loop cleanly. When the service is stopped, the scheduler's background threads
are joined and the process exits with status 0.
