# Autonomous Trade Loop — Module Architecture

## Flow: Discovery → Analysis → Fusion → Execution → Monitoring → Reflection → Planning

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         AUTONOMOUS TRADE LOOP                               │
└─────────────────────────────────────────────────────────────────────────────┘

  ┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
  │   DISCOVERY      │────▶│    ANALYSIS      │────▶│    FUSION        │
  │                  │     │                  │     │                  │
  │ firm/universe/   │     │ tradingagents/   │     │ firm/signals/    │
  │   screener.py    │     │   graph/         │     │   fusion.py      │
  │                  │     │   trading_graph  │     │                  │
  │ - market_screener│     │                  │     │ - quant_gate.py  │
  │ - screen_universe│     │ Multi-agent      │     │ - llm_gate.py    │
  │ - resolve_screen-│     │ LLM debate       │     │                  │
  │   ing_universe   │     │ (4 analysts)     │     │ Hybrid scoring   │
  └──────────────────┘     └──────────────────┘     └──────────────────┘
                                                   │
  ┌──────────────────┐     ┌──────────────────┐     │
  │    PLANNING      │◀────│   EXECUTION      │◀────┘
  │                  │     │                  │
  │ firm/learning/   │     │ firm/execution/  │
  │   improvement_   │     │   alpaca.py      │
  │   queue.py       │     │                  │
  │                  │     │ - submit_paper_  │
  │ - generate_      │     │   order()        │
  │   improvements   │     │ - execute_market │
  │ - queue_improve- │     │   _order()       │
  │   ments()        │     │                  │
  └──────────────────┘     └──────────────────┘
       ▲                          │
       │                          ▼
  ┌──────────────────┐     ┌──────────────────┐
  │   REFLECTION     │────▶│   MONITORING     │
  │                  │     │                  │
  │ firm/learning/   │     │ firm/portfolio/  │
  │   reviewer.py    │     │   sync.py        │
  │                  │     │                  │
  │ - run_regime_    │     │ - sync_positions │
  │   review()       │     │ - monitor        │
  │                  │     │   positions      │
  │ - inject_lessons │     │                  │
  │   _to_memory()   │     │ firm/risk/       │
  │                  │     │   manager.py     │
  │ firm/backtest/   │     │                  │
  │   ablation_      │     │ - check_sector_  │
  │   tracker.py     │     │   limit          │
  │                  │     │ - compute_order_ │
  │ - record_ablation│     │   qty            │
  │ - weekly_summary │     │                  │
  └──────────────────┘     └──────────────────┘
           │                        │
           └────────────────────────┘
                    │
              ┌──────────────┐
              │   SAFETY     │
              │   GATES      │
              └──────────────┘
                    │
              firm/ops/
                killswitch.py
                    │
              - evaluate_kill_switch()
              - check_daily_loss()
              - new_buy_blocked()
```

---

## Key Modules by Phase

### 1. DISCOVERY
| Module | Purpose |
|--------|---------|
| `firm/universe/screener.py` | Technical screening (RSI, ADX, volume ratio) |
| `firm/universe/market_screener.py` | Resolve watchlist vs. market universe |
| `firm/ops/screen_queue.py` | Queue top candidates for analysis |

### 2. ANALYSIS
| Module | Purpose |
|--------|---------|
| `tradingagents/graph/trading_graph.py` | Main agent orchestration |
| `tradingagents/agents/` | Market, Bull, Bear, Research Manager agents |
| `webapp/server.py` | Run management (POST /api/analyze) |

### 3. FUSION
| Module | Purpose |
|--------|---------|
| `firm/signals/fusion.py` | Combine quant + LLM signals |
| `firm/signals/quant_gate.py` | Technical score validation |
| `firm/signals/llm_gate.py` | LLM rating parsing (Buy/Hold/Sell) |

### 4. EXECUTION
| Module | Purpose |
|--------|---------|
| `firm/execution/alpaca.py` | Paper/live order routing |
| `firm/execution/orders.py` | Market order execution |
| `firm/risk/sizing.py` | Position sizing (ATR-based) |

### 5. MONITORING
| Module | Purpose |
|--------|---------|
| `firm/portfolio/sync.py` | Sync Alpaca positions to DB |
| `firm/portfolo/monitor.py` | Scan positions for alerts |
| `firm/risk/manager.py` | Sector limits, position tracking |

### 6. REFLECTION
| Module | Purpose |
|--------|---------|
| `firm/learning/reviewer.py` | End-of-day regime review |
| `firm/backtest/ablation_tracker.py` | Track quant vs. LLM performance deltas |
| `firm/learning/improvement_queue.py` | Generate actionable improvements |

### 7. PLANNING
| Module | Purpose |
|--------|---------|
| `firm/ops/scheduler.py` | Cron jobs (premarket, midday, close) |
| `firm/ops/notifications.py` | Discord/email alerts |
| `firm/config.py` | Risk defaults, guardrails |

---

## Safety Gates (Always Active)

```
┌─────────────────────────────────────────────────────────────┐
│                    EXECUTION GUARDRAILS                     │
├─────────────────────────────────────────────────────────────┤
│  1. paper_trading_days >= 60  (can_auto_execute)           │
│  2. ablation_positive()       (reviewer flag)             │
│  3. fused_pass == True        (fusion threshold)          │
│  4. kill_switch not triggered (daily loss < 3%)           │
│  5. sector_limit respected    (max N per sector)          │
│  6. max_positions <= 15       (portfolio cap)             │
└─────────────────────────────────────────────────────────────┘
```

---

## Scheduler Jobs (Automated Loop)

| Job | Schedule | Function |
|-----|----------|----------|
| `pre_market` | 9:00 AM | Screen universe → queue candidates |
| `midday_check` | 12:00 PM | Sync positions, check kill switch |
| `close_review` | 4:00 PM | Regime review, inject lessons |

---

## Data Flow Summary

```
Watchlist/Market → Screener → Top N Candidates
                                    │
                                    ▼
                            TradingAgents Analysis
                            (4 agents debate)
                                    │
                                    ▼
                            Fusion Engine
                            (quant + LLM scores)
                                    │
                                    ▼
                            Execution Gate Checks
                            (paper days, ablation, kill switch)
                                    │
                                    ▼
                            Paper/Live Order
                                    │
                                    ▼
                            Position Monitoring
                            (P&L, alerts, sector limits)
                                    │
                                    ▼
                            End-of-Day Review
                            (regime, ablation, lessons)
                                    │
                                    ▼
                            Improvement Queue
                            (next day planning)
```
