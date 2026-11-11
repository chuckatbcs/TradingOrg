# Operations Runbook — Trading Firm

## Day-in-the-Life

### Morning (Pre-Market)
1. Verify scheduler is running: `tradingagents firm state`
2. Check Discord for overnight regime review alerts
3. Review fused_signals table for any queued trades:
   ```sql
   SELECT * FROM fused_signals WHERE trade_date = date('now') ORDER BY id DESC;
   ```

### During Market Hours
1. Monitor `/api/health` endpoint for service status
2. Watch Discord for kill-switch triggers or position alerts
3. Review screen_queue for any stuck candidates

### End-of-Day
1. Verify `job_close_review()` completed successfully
2. Check lessons table for new insights:
   ```sql
   SELECT * FROM lessons ORDER BY id DESC LIMIT 10;
   ```
3. Review ablation_snapshots for strategy performance deltas
4. Push changes if any config adjustments were made

## Key Tables

| Table | Purpose | Query Example |
|-------|---------|---------------|
| `fused_signals` | Signal fusion results | `SELECT ticker, fused_score, fused_pass FROM fused_signals ORDER BY id DESC LIMIT 5;` |
| `executions` | Order history | `SELECT * FROM executions WHERE side='buy' ORDER BY created_at DESC;` |
| `positions` | Current holdings | `SELECT * FROM positions ORDER BY market_value DESC;` |
| `kill_switch_events` | Risk triggers | `SELECT * FROM kill_switch_events ORDER BY created_at DESC;` |
| `lessons` | Regime insights | `SELECT * FROM lessons ORDER BY id DESC LIMIT 20;` |
| `ablation_snapshots` | Strategy comparison | `SELECT * FROM ablation_snapshots ORDER BY date DESC;` |
| `llm_call_log` | Cost tracking | `SELECT date, SUM(cost_usd) as total FROM llm_call_log GROUP BY date;` |

## Common Operations

### View Scheduler Status
```bash
python -c "from firm.service import scheduler_state; print(scheduler_state())"
```

### Restart Scheduler
```bash
tradingagents firm serve --force-stop
tradingagents firm serve
```

### Check Live Mode Status
```bash
python -c "from firm.config import FIRM_CONFIG; print(FIRM_CONFIG.can_auto_execute())"
```

### View Current Regime
```bash
python -c "from firm.universe.regime import detect_regime; r=detect_regime(); print(f'{r.label} (mult={r.multiplier})')"
```

### Trigger Manual Review
```bash
python -c "from firm.learning.reviewer import run_regime_review; print(run_regime_review(notify=False))"
```

## Alert Responses

### Kill-Switch Triggered
1. Check `kill_switch_events` table for reason
2. If daily loss > 3%, wait until next trading day
3. Review `positions` table for drawdown sources
4. Consider adjusting `FIRM_DAILY_LOSS_LIMIT_PCT` if false positives

### No Trades Executed
1. Check regime multiplier — bear regime blocks new longs
2. Verify fused signals have `fused_pass=1`
3. Check kill-switch status: `new_buy_blocked()`
4. Review screen queue for candidate availability

### LLM Cost Cap Exceeded
1. Check `llm_call_log` for today's spend
2. Review which models are consuming most tokens
3. Consider reducing `llm_cost_per_1k_tokens_deep` or switching models

## Backup Strategy

Daily SQLite dump automatically stored in `~/.tradingagents/firm/backups/`:
```bash
# Manual backup
cp ~/.tradingagents/firm/firm.db ~/.tradingagents/firm/backups/firm_$(date +%Y%m%d).db
```

## Rollback Procedure

If a deployment causes issues:
1. Stop scheduler: `tradingagents firm serve --force-stop`
2. Restore DB: `cp backup.db ~/.tradingagents/firm/firm.db`
3. Revert code: `git checkout <previous-commit>`
4. Restart: `tradingagents firm serve`

## Contact & Escalation

- **System errors:** Check logs in `~/.tradingagents/firm/logs/`
- **API rate limits:** Wait and retry; check Discord for alert history
- **Data discrepancies:** Verify Alpaca paper account balance matches `positions` table
