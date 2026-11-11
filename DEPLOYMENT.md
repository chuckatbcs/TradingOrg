# Deployment Guide — Trading Firm

## Prerequisites
- Python 3.10+ 
- Alpaca paper trading account (https://alpaca.markets)
- Git repository with `firm-on-upstream` branch

## Quick Start

### 1. Clone and Setup
```bash
git clone https://github.com/<repo>/TradingAgents.git
cd TradingAgents
git checkout firm-on-upstream
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[firm,web,dev]"
```

### 2. Configure Environment
```bash
copy .env.firm.example .env
# Edit .env and add your Alpaca paper API keys:
ALPACA_API_KEY=your_key_here
ALPACA_SECRET_KEY=your_secret_here
```

### 3. Run Tests
```bash
.venv\Scripts\python.exe -m pytest tests/test_firm*.py -v
```

### 4. Start Scheduler Service
```bash
# CLI entry point
tradingagents firm serve

# Or programmatically
python -c "from firm.service import serve; serve()"
```

## Docker Deployment

### Build Image
```bash
docker build -t trading-firm:latest .
```

### Run Container
```bash
docker run -d \
  --name trading-firm \
  -p 8000:8000 \
  -v %USERPROFILE%\.tradingagents:/home/appuser/.tradingagents \
  --env-file .env \
  trading-firm:latest firm serve
```

### Health Check
```bash
curl http://localhost:8000/api/health
```

## Windows Service (Optional)

Register as Windows service using NSSM:
```powershell
nssm install TradingFirm "C:\Users\<user>\TradingOrg\.venv\Scripts\python.exe"
nssm set TradingFirm AppParameters "firm serve"
nssm set TradingFirm AppDirectory "C:\Users\<user>\TradingOrg"
nssm start TradingFirm
```

## Configuration Reference

| Env Var | Default | Description |
|---------|---------|-------------|
| `FIRM_TRADING_MODE` | `paper` | `paper` or `live` |
| `FIRM_ALLOW_LIVE_AUTO_EXECUTE` | `false` | Enable live orders (requires 60+ paper days) |
| `ALPACA_API_KEY` | — | Alpaca API key |
| `ALPACA_SECRET_KEY` | — | Alpaca secret key |
| `FIRM_MAX_POSITIONS` | `15` | Max concurrent positions |
| `FIRM_DAILY_LOSS_LIMIT_PCT` | `0.03` | Kill-switch trigger at 3% daily loss |
| `scheduler_enabled` | `false` | Enable persistent scheduler |

## Monitoring

- **Logs:** Structured JSON to `~/.tradingagents/firm/logs/`
- **Discord alerts:** Configured via `DISCORD_WEBHOOK_URL` in `.env`
- **Metrics:** Prometheus endpoint at `/metrics` (when enabled)

## Troubleshooting

### Scheduler won't start
Check `scheduler_enabled=true` in config and verify no port conflicts.

### No tickers from screener
Regime is likely bear. Check `firm/universe/regime.py` for SPY SMA status.

### Kill-switch triggered
Review `kill_switch_events` table in `firm.db` for last trigger reason.
