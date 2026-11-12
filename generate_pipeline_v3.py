#!/usr/bin/env python3
"""
Pipeline Visualization Generator v3 - High-Quality Design Edition
Generates 8 pages (main + 7 detail) with elevated visual craft
"""

import json
import os
from pathlib import Path

# Design Tokens (Single Source of Truth)
TOKENS = {
    "colors": {
        "bg": "#06090e",
        "bg-elevated": "#0b1018",
        "panel": "#0e141d",
        "panel-hover": "#131d29",
        "border": "#1a2634",
        "border-bright": "#243447",
        "text": "#eef2f7",
        "text-muted": "#7a8d9e",
        "text-dim": "#4a5d6e",
        "accent": "#3b82f6",
        "accent-strong": "#2563eb",
        "accent-dim": "#1e40af",
        "accent-glow": "rgba(59, 130, 246, 0.45)",
        "accent-subtle": "rgba(59, 130, 246, 0.08)",
        "green": "#22c55e",
        "green-dim": "#16a34a",
        "green-glow": "rgba(34, 197, 94, 0.4)",
        "green-subtle": "rgba(34, 197, 94, 0.08)",
        "red": "#ef4444",
        "red-dim": "#dc2626",
        "red-glow": "rgba(239, 68, 68, 0.4)",
        "red-subtle": "rgba(239, 68, 68, 0.08)",
        "yellow": "#f59e0b",
        "yellow-dim": "#d97706",
        "yellow-glow": "rgba(245, 158, 11, 0.4)",
        "yellow-subtle": "rgba(245, 158, 11, 0.08)",
        "purple": "#a855f7",
        "purple-glow": "rgba(168, 85, 247, 0.4)",
        "purple-subtle": "rgba(168, 85, 247, 0.08)",
        "orange": "#fb923c",
        "orange-glow": "rgba(251, 146, 60, 0.4)",
        "orange-subtle": "rgba(251, 146, 60, 0.08)",
    },
    "radius": {"sm": "6px", "md": "10px", "lg": "16px", "xl": "22px", "2xl": "28px"},
    "shadows": {
        "xs": "0 1px 2px rgba(0,0,0,0.4)",
        "sm": "0 2px 8px rgba(0,0,0,0.4)",
        "md": "0 8px 24px rgba(0,0,0,0.45)",
        "lg": "0 16px 48px rgba(0,0,0,0.5)",
        "xl": "0 24px 64px rgba(0,0,0,0.55)",
        "glow": "0 0 32px rgba(59,130,246,0.15)",
    },
    "transitions": {"fast": "100ms ease-out", "base": "180ms ease-out", "slow": "320ms ease-out"},
    "fonts": {
        "mono": "'JetBrains Mono', 'Fira Code', 'SF Mono', Menlo, monospace",
        "ui": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
        "display": "'Space Grotesk', var(--font-ui)",
    },
    "layout": {"container-max": "1300px", "header-h": "72px"},
    "focus-ring": "0 0 0 3px var(--accent-glow)",
}

# Module Definitions
MODULES = [
    {
        "id": "discovery",
        "name": "Discovery",
        "icon": "search",
        "icon_label": "🔍",
        "desc": "Technical screening across watchlist or market universe to surface top candidates for analysis.",
        "route": "/static/pipeline/discovery.html",
        "status": "idle",
        "status_class": "idle",
        "metrics": [
            {"label": "Top N", "value": "3"},
            {"label": "Universe", "value": "Watchlist"},
            {"label": "Screener", "value": "Scoring"},
        ],
        "settings": [
            {"key": "top_n", "type": "number", "label": "Top N Candidates", "hint": "Number of tickers to queue for analysis (1-50)", "min": 1, "max": 50, "value": 3},
            {"key": "universe_mode", "type": "select", "label": "Universe Mode", "hint": "Watchlist = curated ~50 tickers; Market = full screener", "options": ["watchlist", "market"], "value": "watchlist"},
            {"key": "market_screener_max", "type": "number", "label": "Market Screener Max", "hint": "Max tickers to scan in market mode (50-5000)", "min": 50, "max": 5000, "step": 50, "value": 200},
            {"key": "adx_min", "type": "number", "label": "ADX Minimum", "hint": "Trend strength filter - higher = stronger trends (10-50)", "min": 10, "max": 50, "step": 1, "value": 20},
            {"key": "rsi_low", "type": "number", "label": "RSI Low Threshold", "hint": "Oversold level for mean reversion (10-40)", "min": 10, "max": 40, "step": 1, "value": 30},
            {"key": "rsi_high", "type": "number", "label": "RSI High Threshold", "hint": "Overbought level for mean reversion (60-90)", "min": 60, "max": 90, "step": 1, "value": 70},
            {"key": "volume_ratio_min", "type": "number", "label": "Volume Ratio Min", "hint": "Current vs average volume multiplier (0.5-5)", "min": 0.5, "max": 5, "step": 0.1, "value": 1.2},
        ],
        "outputs": [
            {"label": "Last Run", "key": "last_run", "value": None, "empty": "\u2014"},
            {"label": "Candidates Found", "key": "candidates_found", "value": 0, "format": "int"},
            {"label": "Queue Length", "key": "queue_length", "value": 0, "format": "int"},
            {"label": "Top Ticker", "key": "top_ticker", "value": None, "empty": "\u2014"},
        ],
        "blockers": [],
        "decisions": [],
        "module_info": {
            "status": "Idle",
            "route": "/static/pipeline/discovery.html",
            "backend": "firm/universe/screener.py",
            "config": "firm/config.py + .env",
        },
        "gradient": "linear-gradient(135deg, var(--accent) 0%, var(--purple) 100%)",
        "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>',
    },
    {
        "id": "analysis",
        "name": "Analysis",
        "icon": "brain",
        "icon_label": "🧠",
        "desc": "Multi-agent LLM debate (Fundamentals, Sentiment, Technicals, News) \u2192 Bull/Bear \u2192 Research Manager \u2192 Trader \u2192 Risk Team.",
        "route": "/static/pipeline/analysis.html",
        "status": "idle",
        "status_class": "idle",
        "metrics": [
            {"label": "Agents", "value": "4"},
            {"label": "Debate Time", "value": "~10 min"},
            {"label": "Output", "value": "BUY/HOLD/SELL"},
        ],
        "settings": [
            {"key": "analysts", "type": "textarea", "label": "Active Analysts", "hint": "One per line: market, bull, bear, research", "value": "market\nbull\nbear\nresearch"},
            {"key": "debate_rounds", "type": "number", "label": "Debate Rounds", "hint": "Number of discussion iterations (1-10)", "min": 1, "max": 10, "value": 3},
            {"key": "temperature", "type": "number", "label": "Temperature", "hint": "LLM creativity (0.0-1.0)", "min": 0.0, "max": 1.0, "step": 0.1, "value": 0.3},
            {"key": "max_tokens", "type": "number", "label": "Max Tokens", "hint": "Response length limit per agent (500-8000)", "min": 500, "max": 8000, "step": 500, "value": 4000},
        ],
        "outputs": [
            {"label": "Last Run", "key": "last_run", "value": None, "empty": "\u2014"},
            {"label": "Consensus", "key": "consensus", "value": None, "empty": "\u2014"},
            {"label": "Confidence", "key": "confidence", "value": None, "empty": "\u2014"},
            {"label": "Report Path", "key": "report_path", "value": None, "empty": "\u2014"},
        ],
        "blockers": [],
        "decisions": [],
        "module_info": {
            "status": "Idle",
            "route": "/static/pipeline/analysis.html",
            "backend": "firm/signals/analyst_debate.py",
            "config": "firm/config.py + .env",
        },
        "gradient": "linear-gradient(135deg, var(--purple) 0%, var(--accent) 100%)",
        "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 3 3h4a3 3 0 0 0 3-3V5a3 3 0 0 0-3-3h-4z"></path><path d="M8 14h8"></path><path d="M8 18h8"></path><path d="M8 10h8"></path></svg>',
    },
    {
        "id": "fusion",
        "name": "Fusion",
        "icon": "merge",
        "icon_label": "⚗️",
        "desc": "Hybrid scoring combining quant gate (technical validation) + LLM gate (rating parsing) with configurable thresholds.",
        "route": "/static/pipeline/fusion.html",
        "status": "idle",
        "status_class": "idle",
        "metrics": [
            {"label": "Entry Thresh", "value": "0.50"},
            {"label": "Quant Min", "value": "60"},
            {"label": "LLM Conf", "value": "0.70"},
        ],
        "settings": [
            {"key": "fusion_entry_threshold", "type": "number", "label": "Entry Threshold", "hint": "Minimum fused score to pass (0.1-0.9)", "min": 0.1, "max": 0.9, "step": 0.05, "value": 0.5},
            {"key": "quant_min_score", "type": "number", "label": "Quant Min Score", "hint": "Minimum quant gate score (0-100)", "min": 0, "max": 100, "step": 5, "value": 60},
            {"key": "llm_high_confidence", "type": "number", "label": "LLM High Confidence", "hint": "Minimum LLM confidence threshold (0.5-0.95)", "min": 0.5, "max": 0.95, "step": 0.05, "value": 0.7},
            {"key": "regime_filter", "type": "checkbox", "label": "Regime Filter", "hint": "Block new longs in bear regime", "checked": True},
        ],
        "outputs": [
            {"label": "Last Run", "key": "last_run", "value": None, "empty": "\u2014"},
            {"label": "Fused Score", "key": "fused_score", "value": None, "empty": "\u2014"},
            {"label": "Fused Pass", "key": "fused_pass", "value": False, "format": "bool"},
            {"label": "Quant Score", "key": "quant_score", "value": None, "empty": "\u2014"},
            {"label": "LLM Rating", "key": "llm_rating", "value": None, "empty": "\u2014"},
        ],
        "blockers": [],
        "decisions": [],
        "module_info": {
            "status": "Idle",
            "route": "/static/pipeline/fusion.html",
            "backend": "firm/signals/fusion.py",
            "config": "firm/config.py + .env",
        },
        "gradient": "linear-gradient(135deg, var(--orange) 0%, var(--red) 100%)",
        "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 4v16"></path><path d="M16 4v16"></path><path d="M12 4v16"></path><path d="M4 12h16"></path><path d="M4 16h16"></path><path d="M4 8h16"></path></svg>',
    },
    {
        "id": "execution",
        "name": "Execution",
        "icon": "send",
        "icon_label": "\u26a1",
        "desc": "ATR-based position sizing, paper/live order routing via Alpaca, guardrails: paper days \u226560, ablation positive, kill-switch clear.",
        "route": "/static/pipeline/execution.html",
        "status": "blocked",
        "status_class": "blocked",
        "metrics": [
            {"label": "Paper Days", "value": "0 / 60"},
            {"label": "Mode", "value": "Paper"},
            {"label": "Max Positions", "value": "15"},
        ],
        "settings": [
            {"key": "trading_mode", "type": "select", "label": "Trading Mode", "hint": "Paper = simulated; Live = real capital (requires all gates)", "options": ["paper", "live"], "value": "paper"},
            {"key": "allow_live_auto_execute", "type": "checkbox", "label": "Allow Live Auto-Execute", "hint": "Master switch for automated live trading", "checked": False},
            {"key": "min_paper_days", "type": "number", "label": "Min Paper Trading Days", "hint": "Days of paper track record required (0-365)", "min": 0, "max": 365, "value": 60},
            {"key": "require_positive_ablation", "type": "checkbox", "label": "Require Positive Ablation", "hint": "Quant must beat LLM in review", "checked": True},
            {"key": "risk_per_trade", "type": "number", "label": "Risk Per Trade", "hint": "Fraction of equity at risk per position (0.1%-5%)", "min": 0.001, "max": 0.05, "step": 0.001, "value": 0.012},
            {"key": "max_position_pct", "type": "number", "label": "Max Position %", "hint": "Max single position as % of equity (1%-20%)", "min": 0.01, "max": 0.2, "step": 0.005, "value": 0.05},
            {"key": "max_positions", "type": "number", "label": "Max Positions", "hint": "Portfolio position cap (1-50)", "min": 1, "max": 50, "value": 15},
        ],
        "outputs": [
            {"label": "Last Order", "key": "last_order", "value": None, "empty": "\u2014"},
            {"label": "Fill Price", "key": "fill_price", "value": None, "empty": "\u2014"},
            {"label": "Quantity", "key": "qty", "value": None, "empty": "\u2014"},
            {"label": "Order ID", "key": "order_id", "value": None, "empty": "\u2014"},
        ],
        "blockers": [
            {"text": "Paper trading days <strong>0 < 60</strong> required for auto-execute. Current track record is 0 days.", "code": "insufficient_paper_days"},
            {"text": "Live auto-execute <strong>disabled</strong> (FIRM_ALLOW_LIVE_AUTO_EXECUTE=false). Master switch must be enabled for any live orders.", "code": "live_mode_not_allowed"},
            {"text": "Positive ablation review <strong>required</strong> before execution is permitted.", "code": "ablation_required"},
        ],
        "decisions": [
            {"text": "Override paper days requirement for demo mode?", "code": "override_paper_days", "type": "toggle"},
            {"text": "Enable live auto-execute (requires explicit confirmation)", "code": "enable_live", "type": "danger"},
        ],
        "module_info": {
            "status": "Blocked",
            "route": "/static/pipeline/execution.html",
            "backend": "firm/execution/alpaca.py",
            "config": "firm/config.py + .env",
        },
        "gradient": "linear-gradient(135deg, var(--red) 0%, var(--orange) 100%)",
        "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"></line><polygon points="22 2 15 22 11 13 2 9 22 2"></polygon></svg>',
    },
    {
        "id": "monitoring",
        "name": "Monitoring",
        "icon": "activity",
        "icon_label": "📈",
        "desc": "Position sync with Alpaca, real-time P&L tracking, sector limit enforcement, kill-switch monitoring (3% daily loss).",
        "route": "/static/pipeline/monitoring.html",
        "status": "idle",
        "status_class": "idle",
        "metrics": [
            {"label": "Sync Freq", "value": "1 min"},
            {"label": "Sectors", "value": "Max 3/sector"},
            {"label": "Kill Switch", "value": "3% DD"},
        ],
        "settings": [
            {"key": "sync_frequency", "type": "number", "label": "Sync Frequency (sec)", "hint": "Position sync interval (10-300 sec)", "min": 10, "max": 300, "step": 10, "value": 60},
            {"key": "sector_limit", "type": "number", "label": "Sector Limit", "hint": "Max positions per sector (1-10)", "min": 1, "max": 10, "value": 3},
            {"key": "daily_loss_limit_pct", "type": "number", "label": "Daily Loss Limit", "hint": "Kill-switch trigger as % of equity (0.5%-10%)", "min": 0.005, "max": 0.1, "step": 0.005, "value": 0.03},
            {"key": "position_alert_threshold", "type": "number", "label": "Position Alert Threshold", "hint": "Alert when position moves beyond % (5%-50%)", "min": 0.05, "max": 0.5, "step": 0.05, "value": 0.1},
        ],
        "outputs": [
            {"label": "Positions Synced", "key": "positions_synced", "value": 0, "format": "int"},
            {"label": "Open Positions", "key": "open_positions", "value": 0, "format": "int"},
            {"label": "Sector Exposure", "key": "sector_exposure", "value": {}, "empty": "\u2014"},
            {"label": "Kill Switch", "key": "kill_switch_active", "value": False, "format": "bool"},
        ],
        "blockers": [],
        "decisions": [],
        "module_info": {
            "status": "Idle",
            "route": "/static/pipeline/monitoring.html",
            "backend": "firm/ops/monitor.py",
            "config": "firm/config.py + .env",
        },
        "gradient": "linear-gradient(135deg, var(--green) 0%, var(--accent) 100%)",
        "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>',
    },
    {
        "id": "reflection",
        "name": "Reflection",
        "icon": "refresh-cw",
        "icon_label": "🔄",
        "desc": "End-of-day regime review, ablation tracking (quant vs LLM performance), lesson injection into memory for next cycle.",
        "route": "/static/pipeline/reflection.html",
        "status": "idle",
        "status_class": "idle",
        "metrics": [
            {"label": "Regime", "value": "Bear"},
            {"label": "Lessons", "value": "13"},
            {"label": "Ablation", "value": "Weekly"},
        ],
        "settings": [
            {"key": "review_schedule", "type": "text", "label": "Review Schedule", "hint": "Daily review time (HH:MM 24h format)", "value": "16:00"},
            {"key": "ablation_window_days", "type": "number", "label": "Ablation Window (days)", "hint": "Lookback window for quant vs LLM comparison (1-30)", "min": 1, "max": 30, "value": 7},
            {"key": "lesson_retention_days", "type": "number", "label": "Lesson Retention (days)", "hint": "How long lessons stay active (7-365)", "min": 7, "max": 365, "value": 90},
        ],
        "outputs": [
            {"label": "Last Review", "key": "last_review", "value": None, "empty": "\u2014"},
            {"label": "Regime", "key": "regime", "value": "bear"},
            {"label": "Lessons Injected", "key": "lessons_injected", "value": 0, "format": "int"},
            {"label": "Ablation Summary", "key": "ablation_summary", "value": None, "empty": "\u2014"},
        ],
        "blockers": [],
        "decisions": [],
        "module_info": {
            "status": "Idle",
            "route": "/static/pipeline/reflection.html",
            "backend": "firm/learning/regime_review.py",
            "config": "firm/config.py + .env",
        },
        "gradient": "linear-gradient(135deg, var(--purple) 0%, var(--accent) 100%)",
        "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="1 4 1 10 7 10"></polyline><polyline points="23 20 23 14 17 14"></polyline><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"></path></svg>',
    },
    {
        "id": "planning",
        "name": "Planning",
        "icon": "calendar",
        "icon_label": "📅",
        "desc": "Scheduler jobs (pre-market 9AM, midday 12PM, close 4PM), notification routing (Discord/email), next cycle queue preparation.",
        "route": "/static/pipeline/planning.html",
        "status": "idle",
        "status_class": "idle",
        "metrics": [
            {"label": "Jobs", "value": "3"},
            {"label": "Scheduler", "value": "Disabled"},
            {"label": "Next", "value": "Pre-market"},
        ],
        "settings": [
            {"key": "scheduler_enabled", "type": "checkbox", "label": "Scheduler Enabled", "hint": "Enable automated daily scheduler loop", "checked": False},
            {"key": "pre_market_time", "type": "text", "label": "Pre-Market Time", "hint": "Pre-market job time (HH:MM 24h)", "value": "09:00"},
            {"key": "midday_time", "type": "text", "label": "Midday Time", "hint": "Midday job time (HH:MM 24h)", "value": "12:00"},
            {"key": "close_time", "type": "text", "label": "Close Time", "hint": "Market close job time (HH:MM 24h)", "value": "16:00"},
            {"key": "notifications_discord", "type": "checkbox", "label": "Discord Notifications", "hint": "Send alerts to Discord webhook", "checked": True},
            {"key": "notifications_email", "type": "checkbox", "label": "Email Notifications", "hint": "Send alerts via email", "checked": False},
        ],
        "outputs": [
            {"label": "Next Job", "key": "next_job", "value": "pre_market"},
            {"label": "Jobs Registered", "key": "jobs_registered", "value": 3, "format": "int"},
            {"label": "Queue Prepared", "key": "queue_prepared", "value": False, "format": "bool"},
            {"label": "Last Run", "key": "last_run", "value": None, "empty": "\u2014"},
        ],
        "blockers": [
            {"text": "Scheduler <strong>disabled</strong> \u2014 no automated runs will execute.", "code": "scheduler_disabled"},
        ],
        "decisions": [
            {"text": "Enable scheduler for automated daily loop", "code": "enable_scheduler", "type": "primary"},
        ],
        "module_info": {
            "status": "Idle",
            "route": "/static/pipeline/planning.html",
            "backend": "firm/ops/scheduler.py",
            "config": "firm/config.py + .env",
        },
        "gradient": "linear-gradient(135deg, var(--accent) 0%, var(--green) 100%)",
        "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>',
    },
]

# Shared CSS Template (using .format placeholders)
CSS_TEMPLATE = """:root {
    --bg: #06090e;
    --bg-elevated: #0b1018;
    --panel: #0e141d;
    --panel-hover: #131d29;
    --border: #1a2634;
    --border-bright: #243447;
    --text: #eef2f7;
    --text-muted: #7a8d9e;
    --text-dim: #4a5d6e;
    --accent: #3b82f6;
    --accent-strong: #2563eb;
    --accent-dim: #1e40af;
    --accent-glow: rgba(59, 130, 246, 0.45);
    --accent-subtle: rgba(59, 130, 246, 0.08);
    --green: #22c55e;
    --green-dim: #16a34a;
    --green-glow: rgba(34, 197, 94, 0.4);
    --green-subtle: rgba(34, 197, 94, 0.08);
    --red: #ef4444;
    --red-dim: #dc2626;
    --red-glow: rgba(239, 68, 68, 0.4);
    --red-subtle: rgba(239, 68, 68, 0.08);
    --yellow: #f59e0b;
    --yellow-dim: #d97706;
    --yellow-glow: rgba(245, 158, 11, 0.4);
    --yellow-subtle: rgba(245, 158, 11, 0.08);
    --purple: #a855f7;
    --purple-glow: rgba(168, 85, 247, 0.4);
    --purple-subtle: rgba(168, 85, 247, 0.08);
    --orange: #fb923c;
    --orange-glow: rgba(251, 146, 60, 0.4);
    --orange-subtle: rgba(251, 146, 60, 0.08);
    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-lg: 16px;
    --radius-xl: 22px;
    --radius-2xl: 28px;
    --shadow-xs: 0 1px 2px rgba(0,0,0,0.4);
    --shadow-sm: 0 2px 8px rgba(0,0,0,0.4);
    --shadow-md: 0 8px 24px rgba(0,0,0,0.45);
    --shadow-lg: 0 16px 48px rgba(0,0,0,0.5);
    --shadow-xl: 0 24px 64px rgba(0,0,0,0.55);
    --shadow-glow: 0 0 32px rgba(59,130,246,0.15);
    --transition-fast: 100ms ease-out;
    --transition: 180ms ease-out;
    --transition-slow: 320ms ease-out;
    --font-mono: 'JetBrains Mono', 'Fira Code', 'SF Mono', Menlo, monospace;
    --font-ui: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    --font-display: 'Space Grotesk', var(--font-ui);
    --container-max: 1300px;
    --header-h: 72px;
    --focus-ring: 0 0 0 3px var(--accent-glow);
}

@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap');

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

html {{
    scroll-behavior: smooth;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}}
@media (prefers-reduced-motion: reduce) {{
    html {{ scroll-behavior: auto; }}
    *, *::before, *::after {{
        animation-duration: 0.01ms !important;
        transition-duration: 0.01ms !important;
    }}
}}

body {{
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-ui);
    line-height: 1.65;
    min-height: 100vh;
}}

/* Atmospheric Background Layers */
body::before {{
    content: '';
    position: fixed; inset: 0;
    background:
        radial-gradient(ellipse 100% 70% at 30% -20%, var(--accent-subtle), transparent 55%),
        radial-gradient(ellipse 80% 60% at 120% 120%, var(--purple-subtle), transparent 55%),
        radial-gradient(ellipse 60% 50% at -20% 40%, var(--green-subtle), transparent 50%),
        linear-gradient(180deg, var(--bg) 0%, #080c14 100%);
    pointer-events: none; z-index: -2;
}}

body::after {{
    content: '';
    position: fixed; inset: 0;
    background-image:
        linear-gradient(rgba(59,130,246,0.02) 1px, transparent 1px),
        linear-gradient(90deg, rgba(59,130,246,0.02) 1px, transparent 1px);
    background-size: 80px 80px;
    pointer-events: none; z-index: -1;
    mask-image: radial-gradient(ellipse at center, black 25%, transparent 75%);
}}

/* Scrollbar Styling */
::-webkit-scrollbar {{ width: 8px; height: 8px; }}
::-webkit-scrollbar-track {{ background: var(--bg); }}
::-webkit-scrollbar-thumb {{ background: var(--border-bright); border-radius: 4px; border: 2px solid var(--bg); }}
::-webkit-scrollbar-thumb:hover {{ background: var(--accent); }}
::-webkit-scrollbar-corner {{ background: var(--bg); }}

/* Selection */
::selection {{ background: var(--accent-subtle); color: var(--text); }}

/* Focus Visible */
:focus-visible {{ outline: none; box-shadow: var(--focus-ring); border-radius: var(--radius-sm); }}

/* ===== HEADER ===== */
.header {{
    position: sticky; top: 0; z-index: 100;
    height: var(--header-h);
    background: linear-gradient(180deg, rgba(6,9,14,0.98) 0%, rgba(6,9,14,0.88) 100%);
    backdrop-filter: blur(24px) saturate(180%);
    border-bottom: 1px solid var(--border);
}}

.header-inner {{
    max-width: var(--container-max); margin: 0 auto; height: 100%;
    display: flex; align-items: center; justify-content: space-between; gap: 24px;
    padding: 0 24px;
}}

.brand {{
    display: flex; align-items: center; gap: 14px;
    text-decoration: none; color: var(--text);
    padding: 8px 12px 8px 8px; border-radius: var(--radius-md);
    transition: var(--transition-fast);
}}
.brand:hover {{ background: var(--accent-subtle); }}

.brand-mark {{
    width: 44px; height: 44px; border-radius: var(--radius-sm);
    background: linear-gradient(135deg, var(--accent) 0%, var(--purple) 100%);
    display: flex; align-items: center; justify-content: center;
    font-family: var(--font-display); font-weight: 700; font-size: 1.2rem;
    letter-spacing: -0.03em; color: white;
    box-shadow:
        var(--shadow-md),
        0 0 0 1px rgba(255,255,255,0.05),
        0 0 28px var(--accent-glow);
    position: relative; overflow: hidden;
}}
.brand-mark::before {{
    content: ''; position: absolute; inset: 0;
    background: linear-gradient(135deg, rgba(255,255,255,0.2) 0%, transparent 50%);
    opacity: 0; transition: var(--transition);
}}
.brand:hover .brand-mark::before {{ opacity: 1; }}

.brand-text {{ display: flex; flex-direction: column; line-height: 1.15; }}
.brand-title {{
    font-family: var(--font-display); font-size: 1.1rem; font-weight: 600;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, var(--text) 0%, var(--text-muted) 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}}
.brand-subtitle {{
    font-size: 0.6rem; color: var(--text-dim); text-transform: uppercase;
    letter-spacing: 0.12em; font-weight: 500;
}}

.nav {{ display: flex; align-items: center; gap: 6px; }}
.nav-link {{
    padding: 10px 18px; border-radius: var(--radius-md);
    font-size: 0.82rem; font-weight: 500; color: var(--text-muted);
    text-decoration: none; transition: var(--transition-fast);
    border: 1px solid transparent; position: relative;
}}
.nav-link::after {{
    content: ''; position: absolute; bottom: 8px; left: 50%; width: 0; height: 2px;
    background: var(--accent); border-radius: 1px; transition: var(--transition);
    transform: translateX(-50%);
}}
.nav-link:hover {{ color: var(--text); background: var(--panel); border-color: var(--border); }}
.nav-link:hover::after {{ width: 60%; }}
.nav-link.active {{ color: var(--accent); background: var(--accent-subtle); border-color: rgba(59,130,246,0.2); }}
.nav-link.active::after {{ width: 60%; }}

/* ===== MAIN LAYOUT ===== */
.main {{
    max-width: var(--container-max); margin: 0 auto;
    padding: 48px 24px 96px;
}}

.page-header {{
    display: flex; align-items: flex-start; justify-content: space-between; gap: 24px;
    margin-bottom: 48px; flex-wrap: wrap;
}}

.page-title-row {{ display: flex; align-items: center; gap: 20px; }}

.page-icon {{
    width: 72px; height: 72px; border-radius: var(--radius-lg);
    background: {gradient};
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0; position: relative; overflow: hidden;
    box-shadow: var(--shadow-lg), 0 0 40px {glow_color};
}}
.page-icon::before {{
    content: ''; position: absolute; inset: 0;
    background: linear-gradient(135deg, rgba(255,255,255,0.12) 0%, transparent 50%);
}}
.page-icon svg {{ width: 36px; height: 36px; color: white; z-index: 1; }}

.page-title {{
    font-family: var(--font-display); font-size: clamp(2rem, 4vw, 2.75rem);
    font-weight: 700; letter-spacing: -0.03em;
    background: linear-gradient(90deg, var(--text) 0%, var(--text-muted) 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
    line-height: 1.1;
}}

.page-subtitle {{
    color: var(--text-muted); font-size: 1.05rem; max-width: 70ch;
    margin-top: 8px; line-height: 1.75;
}}

.back-btn {{
    display: inline-flex; align-items: center; gap: 10px;
    padding: 12px 20px; background: transparent;
    border: 1px solid var(--border); border-radius: var(--radius-md);
    font-size: 0.82rem; font-weight: 500; color: var(--text-muted);
    text-decoration: none; transition: var(--transition-fast);
    white-space: nowrap;
}}
.back-btn:hover {{ background: var(--panel); border-color: var(--accent); color: var(--accent); }}
.back-btn:focus-visible {{ outline: none; box-shadow: var(--focus-ring); }}
.back-btn svg {{ width: 18px; height: 18px; }}

/* ===== GRID SYSTEM ===== */
.grid-2 {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 28px;
}}
@media (max-width: 1000px) {{
    .grid-2 {{ grid-template-columns: 1fr; }}
    .page-header {{ flex-direction: column; align-items: stretch; }}
    .back-btn {{ align-self: flex-start; }}
}}

/* ===== PANELS ===== */
.panel {{
    background: linear-gradient(180deg, var(--panel) 0%, var(--bg-elevated) 100%);
    border: 1px solid var(--border); border-radius: var(--radius-2xl);
    padding: 32px; transition: var(--transition);
    position: relative; overflow: hidden;
}}
.panel::before {{
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.06), transparent);
}}
.panel:hover {{ border-color: var(--border-bright); }}

.panel-title {{
    display: flex; align-items: center; gap: 12px;
    font-size: 0.68rem; font-weight: 600; text-transform: uppercase;
    letter-spacing: 0.1em; color: var(--text-dim);
    margin-bottom: 28px; padding-bottom: 16px;
    border-bottom: 1px solid var(--border);
}}
.panel-title svg {{ width: 22px; height: 22px; color: var(--accent); flex-shrink: 0; }}

.section {{ margin-bottom: 36px; }}

/* ===== SETTINGS ===== */
.setting-group {{ margin-bottom: 24px; }}

.setting-label {{
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 12px; gap: 16px; flex-wrap: wrap;
}}

.setting-name {{ font-size: 0.9rem; font-weight: 500; }}
.setting-hint {{
    font-size: 0.72rem; color: var(--text-dim); font-style: italic;
    max-width: 340px; text-align: right;
}}

.input-row {{ display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }}

input[type="text"], input[type="number"], select, textarea {{
    background: var(--bg); border: 1px solid var(--border);
    border-radius: var(--radius-md); padding: 14px 18px;
    font-size: 0.9rem; font-family: var(--font-mono); color: var(--text);
    transition: var(--transition-fast); min-width: 0;
    box-shadow: var(--shadow-xs) inset;
}}
input:focus, select:focus, textarea:focus {{
    outline: none; border-color: var(--accent); box-shadow: var(--focus-ring);
}}
input[type="number"] {{ width: 140px; }}
input[type="text"] {{ flex: 1; min-width: 220px; max-width: 400px; }}
select {{ min-width: 220px; cursor: pointer; }}
textarea {{
    min-height: 100px; width: 100%; resize: vertical;
    font-family: var(--font-ui); line-height: 1.7;
}}

/* Toggle Switch */
.toggle {{ position: relative; width: 56px; height: 32px; flex-shrink: 0; }}
.toggle input {{ opacity: 0; width: 0; height: 0; }}
.toggle-slider {{
    position: absolute; cursor: pointer; inset: 0;
    background: var(--border); border-radius: 32px;
    transition: var(--transition-fast); border: 1px solid var(--border);
}}
.toggle-slider::before {{
    position: absolute; content: ""; height: 24px; width: 24px;
    left: 3px; bottom: 3px; background: white; border-radius: 50%;
    transition: var(--transition-fast); box-shadow: var(--shadow-sm);
}}
.toggle input:checked + .toggle-slider {{
    background: var(--accent); border-color: var(--accent);
}}
.toggle input:checked + .toggle-slider::before {{
    transform: translateX(24px);
}}
.toggle input:focus-visible + .toggle-slider {{
    outline: none; box-shadow: var(--focus-ring);
}}

/* Buttons */
.btn-row {{
    display: flex; gap: 14px; margin-top: 32px; padding-top: 24px;
    border-top: 1px solid var(--border); flex-wrap: wrap;
}}

.btn {{
    display: inline-flex; align-items: center; justify-content: center; gap: 10px;
    padding: 16px 32px; border-radius: var(--radius-md);
    font-size: 0.9rem; font-weight: 600; cursor: pointer;
    transition: var(--transition-fast); border: none;
    font-family: var(--font-ui); position: relative; overflow: hidden;
}}
.btn::before {{
    content: ''; position: absolute; inset: 0;
    background: linear-gradient(135deg, rgba(255,255,255,0.1), transparent);
    opacity: 0; transition: var(--transition-fast);
}}
.btn:hover::before {{ opacity: 1; }}
.btn:active {{ transform: scale(0.98); }}
.btn:disabled {{ opacity: 0.5; cursor: not-allowed; transform: none; }}
.btn svg {{ width: 20px; height: 20px; flex-shrink: 0; }}

.btn-primary {{
    background: linear-gradient(135deg, var(--accent) 0%, var(--accent-strong) 100%);
    color: white; box-shadow: 0 4px 20px var(--accent-glow);
}}
.btn-primary:hover {{ transform: translateY(-2px); box-shadow: 0 8px 28px var(--accent-glow); }}

.btn-secondary {{
    background: var(--panel); border: 1px solid var(--border); color: var(--text);
}}
.btn-secondary:hover {{ background: var(--panel-hover); border-color: var(--accent); color: var(--accent); }}

.btn-danger {{
    background: linear-gradient(135deg, var(--red) 0%, var(--red-dim) 100%);
    color: white; box-shadow: 0 4px 20px var(--red-glow);
}}
.btn-danger:hover {{ transform: translateY(-2px); box-shadow: 0 8px 28px var(--red-glow); }}

/* ===== OUTPUTS ===== */
.output-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
}}
.output-item {{
    background: var(--bg); border: 1px solid var(--border);
    border-radius: var(--radius-lg); padding: 22px;
    transition: var(--transition-fast); position: relative; overflow: hidden;
}}
.output-item::before {{
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, var(--accent), var(--purple));
    opacity: 0; transition: var(--transition);
}}
.output-item:hover {{
    border-color: var(--border-bright);
    transform: translateY(-2px);
    box-shadow: var(--shadow-md);
}}
.output-item:hover::before {{ opacity: 1; }}

.output-label {{
    font-size: 0.65rem; color: var(--text-dim);
    text-transform: uppercase; letter-spacing: 0.1em;
    margin-bottom: 10px; font-weight: 600;
}}

.output-value {{
    font-size: 1.15rem; font-weight: 600; font-family: var(--font-mono);
    color: var(--text); word-break: break-word; line-height: 1.4;
    transition: var(--transition-fast);
}}
.output-value.empty {{ color: var(--text-muted); font-style: italic; font-weight: 400; }}
.output-value.success {{ color: var(--green); }}
.output-value.warning {{ color: var(--yellow); }}
.output-value.error {{ color: var(--red); }}
.output-value.bool-true {{ color: var(--green); }}
.output-value.bool-false {{ color: var(--red); }}

/* ===== STATUS BADGE ===== */
.status-badge {{
    display: inline-flex; align-items: center; gap: 8px;
    padding: 10px 20px; border-radius: 100px;
    font-size: 0.68rem; font-weight: 600; text-transform: uppercase;
    letter-spacing: 0.06em; border: 1px solid;
    box-shadow: var(--shadow-xs);
}}

.status-badge.idle {{
    background: rgba(90,106,122,0.15); color: var(--text-muted); border-color: var(--text-muted);
}}
.status-badge.running {{
    background: var(--accent-subtle); color: var(--accent); border-color: var(--accent);
    animation: pulse-glow 2s ease-in-out infinite;
}}
.status-badge.blocked {{
    background: var(--red-subtle); color: var(--red); border-color: var(--red);
}}
.status-badge.success {{
    background: var(--green-subtle); color: var(--green); border-color: var(--green);
}}

@keyframes pulse-glow {{
    0%, 100% {{ box-shadow: 0 0 0 rgba(59,130,246,0); }}
    50% {{ box-shadow: 0 0 16px var(--accent-glow); }}
}}

/* ===== BLOCKERS / DECISIONS ===== */
.blocker-list, .decision-list {{
    display: flex; flex-direction: column; gap: 14px;
}}

.blocker-item, .decision-item {{
    display: flex; align-items: flex-start; gap: 16px;
    padding: 20px; background: var(--bg);
    border: 1px solid var(--border); border-radius: var(--radius-lg);
    transition: var(--transition-fast); position: relative; overflow: hidden;
}}
.blocker-item::before, .decision-item::before {{
    content: ''; position: absolute; top: 0; bottom: 0; left: 0; width: 4px;
}}
.blocker-item::before {{ background: var(--red); }}
.decision-item::before {{ background: var(--yellow); }}

.blocker-item:hover, .decision-item:hover {{
    border-color: var(--border-bright);
    transform: translateX(4px);
}}

.item-dot {{
    width: 12px; height: 12px; border-radius: 50%;
    margin-top: 3px; flex-shrink: 0;
}}
.blocker-item .item-dot {{ background: var(--red); box-shadow: 0 0 16px var(--red-glow); }}
.decision-item .item-dot {{ background: var(--yellow); box-shadow: 0 0 16px var(--yellow-glow); }}

.item-content {{ flex: 1; min-width: 0; }}
.item-title {{
    font-weight: 600; margin-bottom: 8px; line-height: 1.4;
    font-size: 0.92rem;
}}
.item-desc {{
    font-size: 0.82rem; color: var(--text-muted); line-height: 1.65;
}}
.item-code {{
    font-family: var(--font-mono); font-size: 0.7rem;
    background: var(--bg-elevated); padding: 3px 10px;
    border-radius: 4px; color: var(--accent);
    border: 1px solid var(--border); display: inline-block; margin-top: 6px;
}}

/* ===== MODULE INFO ===== */
.info-row {{
    display: flex; justify-content: space-between; padding: 14px 0;
    border-bottom: 1px solid var(--border); align-items: center;
    gap: 16px; flex-wrap: wrap;
}}
.info-row:last-child {{ border-bottom: none; }}
.info-label {{ color: var(--text-muted); font-size: 0.9rem; }}
.info-value {{
    font-family: var(--font-mono); font-size: 0.82rem; color: var(--text);
    text-align: right; word-break: break-word; max-width: 65%;
    background: var(--bg); padding: 6px 12px; border-radius: var(--radius-sm);
    border: 1px solid var(--border);
}}

/* ===== TOAST ===== */
.toast-container {{
    position: fixed; bottom: 28px; right: 28px; z-index: 1000;
    display: flex; flex-direction: column; gap: 12px; pointer-events: none;
}}
.toast {{
    pointer-events: auto; display: flex; align-items: center; gap: 14px;
    padding: 16px 22px; background: var(--panel);
    border: 1px solid var(--border); border-radius: var(--radius-md);
    font-size: 0.85rem; font-weight: 500; box-shadow: var(--shadow-lg);
    animation: toast-in 0.4s cubic-bezier(0.16, 1, 0.3, 1);
    max-width: 380px; border-left: 4px solid var(--accent);
}}
.toast.success {{ border-left-color: var(--green); }}
.toast.error {{ border-left-color: var(--red); }}
.toast.warning {{ border-left-color: var(--yellow); }}
.toast .toast-icon {{ width: 22px; height: 22px; flex-shrink: 0; }}
.toast.success .toast-icon {{ color: var(--green); }}
.toast.error .toast-icon {{ color: var(--red); }}
.toast.warning .toast-icon {{ color: var(--yellow); }}

@keyframes toast-in {{
    from {{ opacity: 0; transform: translateX(120px) scale(0.95); }}
    to {{ opacity: 1; transform: translateX(0) scale(1); }}
}}
@keyframes toast-out {{
    from {{ opacity: 1; transform: translateX(0); }}
    to {{ opacity: 0; transform: translateX(120px); }}
}}

/* ===== ENTRANCE ANIMATIONS ===== */
@keyframes fade-up {{
    from {{ opacity: 0; transform: translateY(20px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}
@keyframes fade-in {{
    from {{ opacity: 0; }}
    to {{ opacity: 1; }}
}}

.section {{ animation: fade-up 0.5s ease-out both; }}
.section:nth-child(1) {{ animation-delay: 0.05s; }}
.section:nth-child(2) {{ animation-delay: 0.1s; }}
.section:nth-child(3) {{ animation-delay: 0.15s; }}
.section:nth-child(4) {{ animation-delay: 0.2s; }}
.section:nth-child(5) {{ animation-delay: 0.25s; }}

.panel {{ animation: fade-up 0.5s ease-out both; }}

.page-header {{ animation: fade-in 0.4s ease-out; }}
.page-title-row {{ animation: fade-up 0.5s ease-out 0.05s both; }}
.page-subtitle {{ animation: fade-up 0.5s ease-out 0.1s both; }}
.back-btn {{ animation: fade-in 0.4s ease-out 0.15s both; }}"""


# Main Page HTML
def render_main_page():
    module_cards = []
    for i, m in enumerate(MODULES):
        status = m["status"]
        status_cfg = {
            "idle": {"label": "Idle", "class": "idle", "badge": "pending", "dot": "var(--text-dim)"},
            "running": {"label": "Running", "class": "running", "badge": "running", "dot": "var(--accent)"},
            "blocked": {"label": "Blocked", "class": "blocked", "badge": "blocked", "dot": "var(--red)"},
            "warning": {"label": "Warning", "class": "warning", "badge": "warning", "dot": "var(--yellow)"},
            "success": {"label": "Complete", "class": "success", "badge": "success", "dot": "var(--green)"},
        }[status]

        metrics_html = "".join(f'<span class="metric"><strong>{met["label"]}:</strong> {met["value"]}</span>' for met in m["metrics"])

        btn_class = "" if status != "blocked" else "primary"
        btn_text = "Resolve" if status == "blocked" else "View Live" if status == "running" else "Configure"

        if i == len(MODULES) - 1:
            arrow = ""
        else:
            arrow = '<div class="stage-arrow"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M12 5l7 7-7 7"></path></svg></div>'

        module_cards.append(f"""
        <div class="pipeline-stage">
            <a href="{m['route']}" class="stage-card {status_cfg['class']}" data-module="{m['id']}" role="listitem" tabindex="0" aria-label="Open {m['name']} configuration - currently {status_cfg['label'].lower()}">
                <div class="stage-icon {status_cfg['class']}" style="--icon-gradient: {m['gradient']};">
                    {m['icon_svg']}
                </div>
                <div class="stage-content">
                    <div class="stage-header">
                        <span class="stage-name">{m['name']}</span>
                        <span class="stage-badge {status_cfg['badge']}">{status_cfg['label']}</span>
                    </div>
                    <p class="stage-desc">{m['desc']}</p>
                    <div class="stage-metrics">{metrics_html}</div>
                </div>
                <div class="stage-actions">
                    <div class="stage-status">
                        <span class="status-label">Status</span>
                        <span class="status-value {status_cfg['class']}">{status_cfg['label']}</span>
                    </div>
                    <button class="stage-btn {btn_class}" onclick="event.stopPropagation(); window.location.href='{m['route']}'">
                        {btn_text}
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M12 5l7 7-7 7"></path></svg>
                    </button>
                </div>
            </a>
            {arrow}
        </div>""")

    total_blockers = sum(len(m["blockers"]) for m in MODULES)
    total_decisions = sum(len(m["decisions"]) for m in MODULES)
    paper_days = 0

    all_blockers = []
    all_decisions = []
    for m in MODULES:
        for b in m["blockers"]:
            all_blockers.append({**b, "module": m["name"], "moduleId": m["id"]})
        for d in m["decisions"]:
            all_decisions.append({**d, "module": m["name"], "moduleId": m["id"]})

    blockers_html = ""
    if all_blockers:
        blockers_html = f"""
        <div class="alert-card blockers">
            <div class="alert-header">
                <div class="alert-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg></div>
                <span class="alert-title">Execution Blockers</span>
                <span class="alert-count">{len(all_blockers)}</span>
            </div>
            <div class="alert-list">
                {"".join(f'<div class="alert-item"><span class="alert-dot"></span><div><strong>{b["module"]}:</strong> {b["text"]}</div></div>' for b in all_blockers)}
            </div>
        </div>"""

    decisions_html = ""
    if all_decisions:
        decisions_html = f"""
        <div class="alert-card decisions">
            <div class="alert-header">
                <div class="alert-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg></div>
                <span class="alert-title">Decision Points</span>
                <span class="alert-count">{len(all_decisions)}</span>
            </div>
            <div class="alert-list">
                {"".join(f'<div class="alert-item"><span class="alert-dot" style="background: var(--yellow); box-shadow: 0 0 10px var(--yellow-glow);"></span><div><strong>{d["module"]}:</strong> {d["text"]}</div></div>' for d in all_decisions)}
            </div>
        </div>"""

    main_css = CSS_TEMPLATE.format(
        gradient="linear-gradient(135deg, var(--accent) 0%, var(--purple) 100%)",
        glow_color="var(--accent-glow)"
    )

    status_dot_class = "error" if total_blockers > 0 else "warning" if total_decisions > 0 else "running"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Trading Pipeline - Autonomous Trade Flow</title>
    <meta name="description" content="Visualize and control the 7-stage autonomous trading workflow from discovery through planning.">
    <style>
{main_css}

        /* ===== MAIN PAGE SPECIFIC ===== */
        .summary-bar {{
            display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px;
            margin-bottom: 40px;
        }}
        @media (max-width: 900px) {{ .summary-bar {{ grid-template-columns: repeat(2, 1fr); }} }}
        @media (max-width: 600px) {{ .summary-bar {{ grid-template-columns: 1fr; }} }}

        .summary-card {{
            background: linear-gradient(180deg, var(--panel) 0%, var(--bg-elevated) 100%);
            border: 1px solid var(--border); border-radius: var(--radius-xl);
            padding: 24px; text-align: center; transition: var(--transition);
        }}
        .summary-card:hover {{ border-color: var(--border-bright); }}
        .summary-label {{ font-size: 0.68rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 8px; }}
        .summary-value {{ font-family: var(--font-display); font-size: clamp(2rem, 5vw, 3rem); font-weight: 700; letter-spacing: -0.02em; line-height: 1; }}
        .summary-value.accent {{ background: linear-gradient(90deg, var(--accent), var(--purple)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }}
        .summary-value.warning {{ color: var(--yellow); }}
        .summary-value.error {{ color: var(--red); }}

        .pipeline-flow {{ display: flex; flex-direction: column; gap: 0; }}
        .pipeline-stage {{ position: relative; }}
        .pipeline-stage:not(:last-child)::before {{
            content: ''; position: absolute; left: 50%; top: 100%; bottom: 0; width: 2px;
            background: linear-gradient(180deg, var(--accent) 0%, var(--border) 100%);
            transform: translateX(-50%);
        }}
        .pipeline-stage.has-running::before {{ background: var(--accent); box-shadow: 0 0 12px var(--accent-glow); }}

        .stage-card {{
            position: relative; z-index: 1;
            display: grid; grid-template-columns: 88px 1fr 300px; gap: 24px;
            background: linear-gradient(180deg, var(--panel) 0%, var(--bg-elevated) 100%);
            border: 1px solid var(--border); border-radius: var(--radius-2xl);
            padding: 28px; transition: var(--transition); text-decoration: none; color: inherit;
            cursor: pointer;
        }}
        .stage-card:hover {{
            border-color: var(--accent); box-shadow: var(--shadow-xl), 0 0 40px var(--accent-glow);
            transform: translateX(8px);
        }}
        .stage-card:focus-visible {{ outline: none; box-shadow: var(--focus-ring), var(--shadow-xl); }}
        .stage-card.blocked {{ border-color: rgba(239,68,68,0.4); }}
        .stage-card.blocked:hover {{ box-shadow: var(--shadow-xl), 0 0 40px var(--red-glow); }}
        .stage-card.warning {{ border-color: rgba(245,158,11,0.4); }}
        .stage-card.warning:hover {{ box-shadow: var(--shadow-xl), 0 0 40px var(--yellow-glow); }}
        .stage-card.success {{ border-color: rgba(34,197,94,0.4); }}
        .stage-card.success:hover {{ box-shadow: var(--shadow-xl), 0 0 40px var(--green-glow); }}
        .stage-card.running {{ border-color: rgba(59,130,246,0.5); }}
        .stage-card.running:hover {{ box-shadow: var(--shadow-xl), 0 0 40px var(--accent-glow); }}

        .stage-icon {{
            width: 64px; height: 64px; border-radius: var(--radius-lg);
            background: var(--icon-gradient);
            display: flex; align-items: center; justify-content: center;
            flex-shrink: 0; position: relative; overflow: hidden;
            box-shadow: var(--shadow-md), 0 0 24px rgba(59,130,246,0.2);
        }}
        .stage-icon::before {{ content: ''; position: absolute; inset: 0; background: linear-gradient(135deg, rgba(255,255,255,0.12) 0%, transparent 50%); }}
        .stage-icon svg {{ width: 30px; height: 30px; color: white; z-index: 1; }}

        .stage-content {{ display: flex; flex-direction: column; justify-content: center; min-width: 0; }}
        .stage-header {{ display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 8px; }}
        .stage-name {{ font-family: var(--font-display); font-size: 1.25rem; font-weight: 700; letter-spacing: -0.02em; }}
        .stage-badge {{ padding: 6px 14px; border-radius: 100px; font-size: 0.65rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em; }}
        .stage-badge.pending {{ background: rgba(90,106,122,0.15); color: var(--text-muted); border: 1px solid var(--text-muted); }}
        .stage-badge.running {{ background: var(--accent-subtle); color: var(--accent); border: 1px solid var(--accent); }}
        .stage-badge.blocked {{ background: var(--red-subtle); color: var(--red); border: 1px solid var(--red); }}
        .stage-badge.warning {{ background: var(--yellow-subtle); color: var(--yellow); border: 1px solid var(--yellow); }}
        .stage-badge.success {{ background: var(--green-subtle); color: var(--green); border: 1px solid var(--green); }}
        .stage-desc {{ color: var(--text-muted); font-size: 0.9rem; line-height: 1.6; margin-bottom: 12px; }}
        .stage-metrics {{ display: flex; flex-wrap: wrap; gap: 16px; }}
        .metric {{ font-size: 0.8rem; color: var(--text-dim); }}
        .metric strong {{ color: var(--text-muted); }}

        .stage-actions {{ display: flex; align-items: center; justify-content: space-between; gap: 16px; padding-left: 16px; border-left: 1px solid var(--border); }}
        .stage-status {{ display: flex; flex-direction: column; gap: 4px; align-items: flex-end; min-width: 120px; }}
        .status-label {{ font-size: 0.62rem; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.1em; }}
        .status-value {{ font-weight: 600; font-size: 0.85rem; }}
        .status-value.idle {{ color: var(--text-muted); }}
        .status-value.running {{ color: var(--accent); }}
        .status-value.blocked {{ color: var(--red); }}
        .status-value.warning {{ color: var(--yellow); }}
        .status-value.success {{ color: var(--green); }}

        .stage-btn {{
            display: inline-flex; align-items: center; gap: 8px;
            padding: 12px 20px; border-radius: var(--radius-md);
            font-size: 0.82rem; font-weight: 600; cursor: pointer;
            transition: var(--transition-fast); border: none;
            font-family: var(--font-ui); white-space: nowrap;
            background: var(--panel); color: var(--text); border: 1px solid var(--border);
        }}
        .stage-btn:hover {{ background: var(--panel-hover); border-color: var(--accent); color: var(--accent); }}
        .stage-btn.primary {{ background: linear-gradient(135deg, var(--accent) 0%, var(--accent-strong) 100%); color: white; box-shadow: 0 4px 16px var(--accent-glow); }}
        .stage-btn.primary:hover {{ transform: translateY(-2px); box-shadow: 0 8px 24px var(--accent-glow); }}

        .stage-arrow {{ position: absolute; right: -12px; top: 50%; transform: translateY(-50%); z-index: 0; }}
        .stage-arrow svg {{ width: 24px; height: 24px; color: var(--border); }}

        .alerts-panel {{ margin-top: 48px; display: flex; flex-direction: column; gap: 16px; }}
        .alert-card {{ background: linear-gradient(180deg, var(--panel) 0%, var(--bg-elevated) 100%); border: 1px solid var(--border); border-radius: var(--radius-xl); overflow: hidden; }}
        .alert-card.blockers {{ border-left: 4px solid var(--red); }}
        .alert-card.decisions {{ border-left: 4px solid var(--yellow); }}
        .alert-header {{ display: flex; align-items: center; gap: 14px; padding: 20px 24px; border-bottom: 1px solid var(--border); }}
        .alert-icon {{ width: 40px; height: 40px; border-radius: var(--radius-md); display: flex; align-items: center; justify-content: center; flex-shrink: 0; }}
        .alert-card.blockers .alert-icon {{ background: var(--red-subtle); color: var(--red); }}
        .alert-card.decisions .alert-icon {{ background: var(--yellow-subtle); color: var(--yellow); }}
        .alert-icon svg {{ width: 20px; height: 20px; }}
        .alert-title {{ font-family: var(--font-display); font-size: 1rem; font-weight: 600; }}
        .alert-count {{ margin-left: auto; padding: 4px 12px; background: var(--bg); border: 1px solid var(--border); border-radius: 100px; font-size: 0.75rem; font-weight: 600; font-family: var(--font-mono); }}
        .alert-list {{ padding: 16px 24px 20px; }}
        .alert-item {{ display: flex; gap: 14px; padding: 12px 0; border-bottom: 1px solid var(--border); }}
        .alert-item:last-child {{ border-bottom: none; }}
        .alert-dot {{ width: 10px; height: 10px; border-radius: 50%; margin-top: 4px; flex-shrink: 0; background: var(--red); box-shadow: 0 0 10px var(--red-glow); }}
        .alert-card.decisions .alert-dot {{ background: var(--yellow); box-shadow: 0 0 10px var(--yellow-glow); }}
        .alert-item div {{ flex: 1; font-size: 0.88rem; line-height: 1.6; }}
        .alert-item strong {{ color: var(--text); }}

        .system-status {{ display: flex; align-items: center; gap: 12px; padding: 14px 24px; background: var(--panel); border: 1px solid var(--border); border-radius: var(--radius-lg); font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em; }}
        .status-dot {{ width: 10px; height: 10px; border-radius: 50%; box-shadow: 0 0 12px currentColor; }}
        .status-dot.warning {{ color: var(--yellow); box-shadow: 0 0 12px var(--yellow-glow); animation: pulse 2.5s ease-in-out infinite; }}
        .status-dot.error {{ color: var(--red); box-shadow: 0 0 12px var(--red-glow); animation: pulse 2.5s ease-in-out infinite; }}
        .status-dot.running {{ color: var(--accent); box-shadow: 0 0 12px var(--accent-glow); animation: pulse-running 1.5s ease-in-out infinite; }}

        @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.5; }} }}
        @keyframes pulse-running {{ 0%, 100% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: 0.6; transform: scale(1.1); }} }}

        @media (max-width: 1000px) {{
            .stage-card {{ grid-template-columns: 72px 1fr; grid-template-rows: auto auto 1fr; }}
            .stage-icon {{ grid-row: 1 / 3; margin-top: 0; width: 56px; height: 56px; }}
            .stage-actions {{ grid-column: 2; flex-direction: row; justify-content: space-between; align-items: center; padding-left: 0; border-left: none; border-top: 1px solid var(--border); padding-top: 16px; margin-top: 8px; }}
            .stage-status {{ align-items: flex-start; }}
            .nav {{ order: 3; width: 100%; justify-content: center; }}
            .brand-text {{ display: none; }}
            .brand-mark {{ width: 48px; height: 48px; font-size: 1.3rem; }}
        }}
        @media (max-width: 760px) {{
            .stage-card {{ grid-template-columns: 1fr; text-align: center; }}
            .stage-icon {{ margin: 0 auto; grid-row: 1; }}
            .stage-header {{ justify-content: center; }}
            .stage-metrics {{ justify_content: center; }}
            .stage-actions {{ flex-direction: column; width: 100%; }}
            .stage-status {{ align-items: center; width: 100%; }}
            .stage-btn {{ width: 100%; justify-content: center; }}
        }}
    </style>
</head>
<body>
    <header class="header" role="banner">
        <div class="header-inner">
            <a href="/static/pipeline.html" class="brand" aria-label="Pipeline Overview">
                <div class="brand-mark">TA</div>
                <div class="brand-text">
                    <span class="brand-title">TradingAgents Pipeline</span>
                    <span class="brand-subtitle">Autonomous Trade Flow</span>
                </div>
            </a>
            <nav class="nav" aria-label="Main navigation">
                <a href="/" class="nav-link">Research</a>
                <a href="/firm" class="nav-link">Firm Dashboard</a>
                <a href="/static/pipeline.html" class="nav-link active" aria-current="page">Pipeline</a>
            </nav>
            <div class="header-actions">
                <div class="system-status" id="systemStatus">
                    <span class="status-dot {status_dot_class}"></span>
                    <span>Execution Blocked</span>
                </div>
            </div>
        </div>
    </header>

    <main class="main" role="main">
        <div class="summary-bar" id="summaryBar">
            <div class="summary-card">
                <span class="summary-label">Stages</span>
                <span class="summary-value accent">{len(MODULES)}</span>
            </div>
            <div class="summary-card">
                <span class="summary-label">Blocked</span>
                <span class="summary-value error">{sum(1 for m in MODULES if m['status'] == 'blocked')}</span>
            </div>
            <div class="summary-card">
                <span class="summary-label">Decisions</span>
                <span class="summary-value warning">{total_decisions}</span>
            </div>
            <div class="summary-card">
                <span class="summary-label">Paper Days</span>
                <span class="summary-value warning">{paper_days} / 60</span>
            </div>
        </div>

        <div class="pipeline-flow" id="pipelineFlow">
            {"".join(module_cards)}
        </div>

        <div class="alerts-panel" id="alertsPanel">
            {blockers_html}
            {decisions_html}
        </div>
    </main>

    <div class="toast-container" id="toastContainer" aria-live="polite" aria-atomic="true"></div>

    <script>
        // Main page interactivity
        document.querySelectorAll('.stage-card').forEach(card => {{
            card.addEventListener('keydown', (e) => {{
                if (e.key === 'Enter' || e.key === ' ') {{
                    e.preventDefault();
                    window.location.href = card.href;
                }}
            }});
        }});

        // Staggered entrance animation
        document.querySelectorAll('.stage-card').forEach((card, i) => {{
            card.style.animation = 'fade-up 0.5s ease-out ' + (i * 0.08) + 's both';
        }});
    </script>
</body>
</html>"""
    return html


# Detail Page HTML
def render_detail_page(module):
    settings_html = ""
    for s in module["settings"]:
        if s["type"] == "number":
            step = s.get("step", 1)
            settings_html += f"""
                <div class="setting-group">
                    <div class="setting-label">
                        <span class="setting-name">{s['label']}</span>
                        <span class="setting-hint">{s['hint']}</span>
                    </div>
                    <input type="number" id="setting_{s['key']}" value="{s['value']}" min="{s['min']}" max="{s['max']}" step="{step}" class="input-row">
                </div>"""
        elif s["type"] == "select":
            options_html = "".join(f'<option value="{opt}" {"selected" if opt == s["value"] else ""}>{opt}</option>' for opt in s["options"])
            settings_html += f"""
                <div class="setting-group">
                    <div class="setting-label">
                        <span class="setting-name">{s['label']}</span>
                        <span class="setting-hint">{s['hint']}</span>
                    </div>
                    <select id="setting_{s['key']}" class="input-row" style="width:100%;max-width:360px;">{options_html}</select>
                </div>"""
        elif s["type"] == "checkbox":
            settings_html += f"""
                <div class="setting-group">
                    <div class="setting-label">
                        <span class="setting-name">{s['label']}</span>
                        <span class="setting-hint">{s['hint']}</span>
                    </div>
                    <label class="toggle"><input type="checkbox" id="setting_{s['key']}" {"checked" if s["checked"] else ""}><span class="toggle-slider"></span></label>
                </div>"""
        elif s["type"] == "textarea":
            settings_html += f"""
                <div class="setting-group">
                    <div class="setting-label">
                        <span class="setting-name">{s['label']}</span>
                        <span class="setting-hint">{s['hint']}</span>
                    </div>
                    <textarea id="setting_{s['key']}" class="input-row">{s['value']}</textarea>
                </div>"""
        elif s["type"] == "text":
            settings_html += f"""
                <div class="setting-group">
                    <div class="setting-label">
                        <span class="setting-name">{s['label']}</span>
                        <span class="setting-hint">{s['hint']}</span>
                    </div>
                    <input type="text" id="setting_{s['key']}" value="{s['value']}" class="input-row">
                </div>"""

    outputs_html = ""
    for o in module["outputs"]:
        val = o["value"]
        empty = o.get("empty", "\u2014")
        fmt = o.get("format", "raw")
        if val is None or val == "":
            display = empty
            css_class = "empty"
        elif fmt == "bool":
            display = "Enabled" if val else "Disabled"
            css_class = "bool-true" if val else "bool-false"
        elif fmt == "int":
            display = str(val)
            css_class = ""
        else:
            display = str(val)
            css_class = ""
        outputs_html += f"""
                <div class="output-item">
                    <div class="output-label">{o['label']}</div>
                    <div class="output-value {css_class}">{display}</div>
                </div>"""

    blockers_html = ""
    if module["blockers"]:
        blockers_html = f"""
                <section class="section">
                    <div class="panel" style="border-color: rgba(239,68,68,0.3);">
                        <h2 class="panel-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg> Blockers ({len(module['blockers'])})</h2>
                        <div class="blocker-list">
                            {"".join(f'''
                            <div class="blocker-item">
                                <span class="item-dot"></span>
                                <div class="item-content">
                                    <div class="item-title">{b["text"]}</div>
                                    <code class="item-code">{b["code"]}</code>
                                </div>
                            </div>''' for b in module["blockers"])}
                        </div>
                    </div>
                </section>"""

    decisions_html = ""
    if module["decisions"]:
        decisions_html = f"""
                <section class="section">
                    <div class="panel" style="border-color: rgba(245,158,11,0.3);">
                        <h2 class="panel-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg> Decision Points ({len(module['decisions'])})</h2>
                        <div class="decision-list">
                            {"".join(f'''
                            <div class="decision-item">
                                <span class="item-dot"></span>
                                <div class="item-content">
                                    <div class="item-title">{d["text"]}</div>
                                    <code class="item-code">{d["code"]}</code>
                                </div>
                            </div>''' for d in module["decisions"])}
                        </div>
                    </div>
                </section>"""

    info = module["module_info"]
    info_rows = f"""
                            <div class="info-row"><span class="info-label">Status</span><span class="status-badge {info['status'].lower()}">{info['status']}</span></div>
                            <div class="info-row"><span class="info-label">Route</span><code class="info-value">{info['route']}</code></div>
                            <div class="info-row"><span class="info-label">Backend Module</span><code class="info-value">{info['backend']}</code></div>
                            <div class="info-row"><span class="info-label">Config Source</span><code class="info-value">{info['config']}</code></div>"""

    # Default settings JSON for JS
    default_settings_js = "{"
    for s in module["settings"]:
        if s["type"] == "number":
            default_settings_js += f'"{s["key"]}": {{"type": "number", "label": "{s["label"]}", "hint": "{s["hint"]}", "min": {s["min"]}, "max": {s["max"]}, "step": {s.get("step", 1)}, "value": {s["value"]}}},'
        elif s["type"] == "select":
            opts = '", "'.join(s["options"])
            default_settings_js += f'"{s["key"]}": {{"type": "select", "label": "{s["label"]}", "hint": "{s["hint"]}", "options": ["{opts}"], "value": "{s["value"]}"}},'
        elif s["type"] == "checkbox":
            default_settings_js += f'"{s["key"]}": {{"type": "checkbox", "label": "{s["label"]}", "hint": "{s["hint"]}", "checked": {str(s["checked"]).lower()}}},'
        elif s["type"] == "textarea":
            default_settings_js += f'"{s["key"]}": {{"type": "textarea", "label": "{s["label"]}", "hint": "{s["hint"]}", "value": "{s["value"]}"}},'
        elif s["type"] == "text":
            default_settings_js += f'"{s["key"]}": {{"type": "text", "label": "{s["label"]}", "hint": "{s["hint"]}", "value": "{s["value"]}"}},'
    default_settings_js = default_settings_js.rstrip(",") + "}"

    # Extract glow color from gradient
    glow_color = module['gradient'].split(',')[0].replace('linear-gradient(135deg, ', '').replace(' 0%', '').strip()

    detail_css = CSS_TEMPLATE.format(
        gradient=module['gradient'],
        glow_color=glow_color
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{module['name']} - Trading Pipeline</title>
    <meta name="description" content="{module['desc']}">
    <style>
{detail_css}

        /* Detail page specific */
        .page-icon {{ background: {module['gradient']}; }}
    </style>
</head>
<body>
    <header class="header" role="banner">
        <div class="header-inner">
            <a href="/static/pipeline.html" class="brand" aria-label="Back to Pipeline Overview">
                <div class="brand-mark">TA</div>
                <div class="brand-text">
                    <span class="brand-title">TradingAgents Pipeline</span>
                    <span class="brand-subtitle">Autonomous Trade Flow</span>
                </div>
            </a>
            <nav class="nav" aria-label="Main navigation">
                <a href="/" class="nav-link">Research</a>
                <a href="/firm" class="nav-link">Firm Dashboard</a>
                <a href="/static/pipeline.html" class="nav-link active" aria-current="page">Pipeline</a>
            </nav>
        </div>
    </header>

    <main class="main" role="main">
        <div class="page-header">
            <div class="page-title-row">
                <div class="page-icon">{module['icon_svg']}</div>
                <div>
                    <h1 class="page-title">{module['name']}</h1>
                    <p class="page-subtitle">{module['desc']}</p>
                </div>
            </div>
            <a href="/static/pipeline.html" class="back-btn">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5"></path><polyline points="12 19 5 12 12 5"></polyline></svg>
                Back to Pipeline
            </a>
        </div>

        <div class="grid-2">
            <div>
                <section class="section">
                    <div class="panel">
                        <h2 class="panel-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path></svg> Settings</h2>
                        {settings_html}
                        <div class="btn-row">
                            <button class="btn btn-primary" onclick="saveSettings()"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"></path><polyline points="17 21 17 13 7 13 7 21"></polyline><polyline points="7 3 7 8 15 8"></polyline></svg> Save Settings</button>
                            <button class="btn btn-secondary" onclick="resetSettings()"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="1 4 1 10 7 10"></polyline><polyline points="23 20 23 14 17 14"></polyline><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"></path></svg> Reset to Defaults</button>
                        </div>
                    </div>
                </section>
            </div>

            <div>
                <section class="section">
                    <div class="panel">
                        <h2 class="panel-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg> Live Outputs</h2>
                        <div class="output-grid" id="outputsGrid">
                            {outputs_html}
                        </div>
                    </div>
                </section>
                {blockers_html}
                {decisions_html}
                <section class="section">
                    <div class="panel">
                        <h2 class="panel-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg> Module Info</h2>
                        <div style="display: flex; flex-direction: column; gap: 8px;">
                            {info_rows}
                        </div>
                    </div>
                </section>
            </div>
        </div>
    </main>

    <div class="toast-container" id="toastContainer" aria-live="polite" aria-atomic="true"></div>

    <script>
        const moduleId = '{module['id']}';
        const defaultSettings = {default_settings_js};
        let currentSettings = {{}};

        // Deep merge utility - fixes the shallow merge bug
        function deepMerge(target, source) {{
            const result = {{ ...target }};
            for (const key of Object.keys(source)) {{
                if (source[key] && typeof source[key] === 'object' && !Array.isArray(source[key]) &&
                    target[key] && typeof target[key] === 'object' && !Array.isArray(target[key])) {{
                    result[key] = deepMerge(target[key], source[key]);
                }} else {{
                    result[key] = source[key];
                }}
            }}
            return result;
        }}

        function loadSettings() {{
            const saved = localStorage.getItem('pipeline_settings_' + moduleId);
            if (saved) {{
                try {{
                    const parsed = JSON.parse(saved);
                    // Deep merge with defaults to preserve structure
                    currentSettings = deepMerge(defaultSettings, parsed);
                }} catch (e) {{
                    currentSettings = {{ ...defaultSettings }};
                }}
            }} else {{
                currentSettings = {{ ...defaultSettings }};
            }}
            renderSettings();
        }}

        function renderSettings() {{
            Object.keys(currentSettings).forEach(key => {{
                const el = document.getElementById('setting_' + key);
                if (el) {{
                    const settingDef = currentSettings[key];
                    const val = (settingDef && typeof settingDef === 'object' && 'value' in settingDef)
                        ? settingDef.value : settingDef;
                    if (el.type === 'checkbox') {{ el.checked = val; }}
                    else if (el.tagName === 'SELECT') {{ el.value = val; }}
                    else {{ el.value = val; }}
                }}
            }});
        }}

        function saveSettings() {{
            Object.keys(currentSettings).forEach(key => {{
                const el = document.getElementById('setting_' + key);
                if (el) {{
                    if (el.type === 'checkbox') {{ currentSettings[key] = el.checked; }}
                    else if (el.tagName === 'SELECT') {{ currentSettings[key] = el.value; }}
                    else if (el.type === 'number') {{ currentSettings[key] = parseFloat(el.value) || 0; }}
                    else {{ currentSettings[key] = el.value; }}
                }}
            }});
            localStorage.setItem('pipeline_settings_' + moduleId, JSON.stringify(currentSettings));
            showToast('Settings saved to browser storage', 'success');
        }}

        function resetSettings() {{
            currentSettings = {{ ...defaultSettings }};
            renderSettings();
            localStorage.removeItem('pipeline_settings_' + moduleId);
            showToast('Settings reset to defaults', 'warning');
        }}

        function showToast(message, type = 'info') {{
            const container = document.getElementById('toastContainer');
            const toast = document.createElement('div');
            toast.className = 'toast ' + type;
            const iconSvg = type === 'success' ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>' :
                             type === 'error' ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>' :
                             type === 'warning' ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>' :
                             '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>';
            toast.innerHTML = '<span class="toast-icon">' + iconSvg + '</span><span>' + message + '</span>';
            container.appendChild(toast);
            setTimeout(() => {{ toast.style.animation = 'toast-out 0.3s ease-in forwards'; setTimeout(() => toast.remove(), 300); }}, 3500);
        }}

        // Auto-save on change (debounced)
        let saveTimer;
        document.addEventListener('change', (e) => {{
            if (e.target.id && e.target.id.startsWith('setting_')) {{
                clearTimeout(saveTimer);
                saveTimer = setTimeout(saveSettings, 800);
            }}
        })});  // <-- Fixed: was }))); extra closing

        // Keyboard shortcut: Ctrl/Cmd+S to save
        document.addEventListener('keydown', (e) => {{
            if ((e.ctrlKey || e.metaKey) && e.key === 's') {{
                e.preventDefault();
                saveSettings();
            }}
        })});  // <-- Fixed: was }))); extra closing

        loadSettings();
    </script>
</body>
</html>"""
    return html


# Generate All Pages
def main():
    output_dir = Path("webapp/static/pipeline")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate main page
    main_html = render_main_page()
    (output_dir.parent / "pipeline.html").write_text(main_html, encoding="utf-8")
    print(f"Generated: {output_dir.parent / 'pipeline.html'}")

    # Generate detail pages
    for module in MODULES:
        detail_html = render_detail_page(module)
        (output_dir / f"{module['id']}.html").write_text(detail_html, encoding="utf-8")
        print(f"Generated: {output_dir / f'{module['id']}.html'}")

    print(f"\nAll {len(MODULES)+1} pages generated successfully!")


if __name__ == "__main__":
    main()