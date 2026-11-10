"""Firm-wide configuration loaded from environment variables."""

from __future__ import annotations

import os
from datetime import date, datetime
from dataclasses import dataclass, field, fields
from pathlib import Path


try:
    from dotenv import find_dotenv, load_dotenv

    load_dotenv(find_dotenv(usecwd=True))
    load_dotenv(find_dotenv(".env.enterprise", usecwd=True), override=False)
except ImportError:
    pass


_FIRM_HOME = Path(os.path.expanduser("~")) / ".tradingagents" / "firm"



def _env_bool(key: str, default: bool) -> bool:
    raw = os.environ.get(key)
    if raw is None or raw == "":
        return default
    return raw.strip().lower() in ("true", "1", "yes", "on")


def _env_float(key: str, default: float) -> float:
    raw = os.environ.get(key)
    return float(raw) if raw not in (None, "") else default


def _env_int(key: str, default: int) -> int:
    raw = os.environ.get(key)
    return int(raw) if raw not in (None, "") else default


@dataclass
class FirmConfig:
    """Moderate-risk defaults derived from trading-platform + Gemini experiments."""

    # Storage
    data_dir: Path = field(default_factory=lambda: _FIRM_HOME)

    # Trading mode — paper is the hard default
    trading_mode: str = "paper"  # paper | live
    allow_live_auto_execute: bool = False

    # Live-execute guardrails
    min_paper_days: int = 60
    require_positive_ablation: bool = True

    # Paper-only routing
    paper_url: str = "https://paper-api.alpaca.markets"

    # Alpaca
    alpaca_api_key: str = ""
    alpaca_secret_key: str = ""
    alpaca_base_url: str = "https://paper-api.alpaca.markets"
    alpaca_data_url: str = "https://data.alpaca.markets"

    # Risk limits
    max_positions: int = 15
    max_position_pct: float = 0.05
    daily_loss_limit_pct: float = 0.03
    risk_per_trade: float = 0.012
    stop_atr_mult: float = 2.0
    target_atr_mult: float = 3.0
    max_sector_positions: int = 3
    sector_warn_pct: float = 0.30

    # Hybrid fusion thresholds
    quant_min_score: float = 60.0
    screener_adx_min: float = 20.0
    screener_rsi_low: float = 30.0
    screener_rsi_high: float = 70.0
    screener_volume_ratio_min: float = 1.2
    screener_mode: str = "scoring"  # strict (all filters) | scoring (rank by score)
    fusion_entry_threshold: float = 0.5
    entry_ratings: tuple[str, ...] = ("Buy", "Overweight")
    exit_ratings: tuple[str, ...] = ("Sell", "Underweight")

    # Auto-execution throttles
    auto_buy_per_scan_cap: int = 6
    auto_buy_cooldown_minutes: int = 60
    max_entry_spread_pct: float = 0.003

    # LLM cost circuit breaker
    llm_cost_cap_daily: float = 10.0
    llm_cost_per_1k_tokens_quick: float = 0.0
    llm_cost_per_1k_tokens_deep: float = 0.0

    # Scheduler (ET)
    scheduler_enabled: bool = False
    premarket_screen_top_n: int = 5

    # Universe / market screener (stage 1)
    universe_mode: str = "watchlist"  # watchlist | market
    market_screener_max: int = 200
    market_screener_min_price: float = 5.0
    market_screener_actives_top: int = 100
    market_screener_include_actives: bool = True
    market_screener_include_actives_by_trades: bool = True
    market_screener_include_movers: bool = True
    market_screener_movers_min_pct: float = 2.0
    market_screener_include_watchlist: bool = True
    market_screener_include_spy_holdings: bool = False
    market_screener_spy_holdings_top: int = 15

    # Notifications
    discord_webhook_url: str = ""

    # LIVE_MODE env var: "1" enables live trading override
    live_mode_env: str = os.environ.get("LIVE_MODE", "0")

    @classmethod
    def from_env(cls) -> "FirmConfig":
        mode = os.environ.get("FIRM_TRADING_MODE", "paper").strip().lower()
        paper_url = "https://paper-api.alpaca.markets"
        live_url = "https://api.alpaca.markets"

        return cls(
            data_dir=Path(os.environ.get("FIRM_DATA_DIR", str(_FIRM_HOME))),
            trading_mode=mode,
            allow_live_auto_execute=_env_bool("FIRM_ALLOW_LIVE_AUTO_EXECUTE", False),
            min_paper_days=_env_int("FIRM_MIN_PAPER_DAYS", 60),
            require_positive_ablation=_env_bool("FIRM_REQUIRE_POSITIVE_ABLATION", True),
            alpaca_api_key=os.environ.get("ALPACA_API_KEY", ""),
            alpaca_secret_key=os.environ.get("ALPACA_SECRET_KEY")
            or os.environ.get("ALPACA_API_SECRET", ""),
            alpaca_base_url=os.environ.get(
                "ALPACA_BASE_URL", live_url if mode == "live" else paper_url
            ),
            alpaca_data_url=os.environ.get("ALPACA_DATA_URL", "https://data.alpaca.markets"),
            max_positions=_env_int("FIRM_MAX_POSITIONS", 15),
            max_position_pct=_env_float("FIRM_MAX_POSITION_PCT", 0.05),
            daily_loss_limit_pct=_env_float("FIRM_DAILY_LOSS_LIMIT_PCT", 0.03),
            risk_per_trade=_env_float("FIRM_RISK_PER_TRADE", 0.012),
            quant_min_score=_env_float("FIRM_QUANT_MIN_SCORE", 60.0),
            screener_adx_min=_env_float("FIRM_SCREENER_ADX_MIN", 20.0),
            screener_rsi_low=_env_float("FIRM_SCREENER_RSI_LOW", 30.0),
            screener_rsi_high=_env_float("FIRM_SCREENER_RSI_HIGH", 70.0),
            screener_volume_ratio_min=_env_float("FIRM_SCREENER_VOLUME_RATIO_MIN", 1.2),
            screener_mode=os.environ.get("FIRM_SCREENER_MODE", "scoring").strip().lower(),
            fusion_entry_threshold=_env_float("FIRM_FUSION_ENTRY_THRESHOLD", 0.5),
            scheduler_enabled=_env_bool("FIRM_SCHEDULER_ENABLED", False),
            premarket_screen_top_n=_env_int("FIRM_PREMARKET_SCREEN_TOP_N", 5),
            universe_mode=os.environ.get("FIRM_UNIVERSE_MODE", "watchlist").strip().lower(),
            market_screener_max=_env_int("FIRM_MARKET_SCREENER_MAX", 200),
            market_screener_min_price=_env_float("FIRM_MARKET_SCREENER_MIN_PRICE", 5.0),
            market_screener_actives_top=_env_int("FIRM_MARKET_SCREENER_ACTIVES_TOP", 100),
            market_screener_include_actives=_env_bool("FIRM_MARKET_SCREENER_INCLUDE_ACTIVES", True),
            market_screener_include_actives_by_trades=_env_bool(
                "FIRM_MARKET_SCREENER_INCLUDE_ACTIVES_BY_TRADES", True
            ),
            market_screener_include_movers=_env_bool("FIRM_MARKET_SCREENER_INCLUDE_MOVERS", True),
            market_screener_movers_min_pct=_env_float("FIRM_MARKET_SCREENER_MOVERS_MIN_PCT", 2.0),
            market_screener_include_watchlist=_env_bool("FIRM_MARKET_SCREENER_INCLUDE_WATCHLIST", True),
            market_screener_include_spy_holdings=_env_bool(
                "FIRM_MARKET_SCREENER_INCLUDE_SPY_HOLDINGS", False
            ),
            market_screener_spy_holdings_top=_env_int("FIRM_MARKET_SCREENER_SPY_HOLDINGS_TOP", 15),
            discord_webhook_url=os.environ.get("DISCORD_WEBHOOK_URL", ""),
            llm_cost_cap_daily=_env_float("FIRM_LLM_COST_CAP_DAILY", 10.0),
            llm_cost_per_1k_tokens_quick=_env_float("FIRM_LLM_COST_PER_1K_TOKENS_QUICK", 0.0),
            llm_cost_per_1k_tokens_deep=_env_float("FIRM_LLM_COST_PER_1K_TOKENS_DEEP", 0.0),
            live_mode_env=os.environ.get("LIVE_MODE", "0"),
        )

    @classmethod
    def from_merged(cls) -> "FirmConfig":
        """Defaults <- user_settings.json <- env (env wins when set)."""
        from firm.user_settings import TUNABLE_ENV, TUNABLE_KEYS, load_user_settings

        cfg = cls.from_env()
        user = load_user_settings(cfg.data_dir)
        for key in TUNABLE_KEYS:
            env_key = TUNABLE_ENV[key]
            if os.environ.get(env_key) in (None, "") and key in user:
                setattr(cfg, key, user[key])
        return cfg

    @property
    def paper_trading_days(self) -> int:
        """Alias for paper_trading_days_count() on the config instance."""
        return paper_trading_days_count()

    @property
    def ablation_positive_flag(self) -> bool:
        """Alias for ablation_positive() on the config instance."""
        return ablation_positive()

    def can_auto_execute(self) -> dict:
        """
        Determine whether auto-execution should be allowed in the current env.

        Returns:
            dict: {'allowed': bool, 'reason': str | None, 'required': list[str]}
                If allowed is False, reason describes the first blocking condition.
        """
        # Guard 1: paper_trading_days >= min_paper_days
        paper_days = self.paper_trading_days
        if paper_days < self.min_paper_days:
            return {
                "allowed": False,
                "reason": f"insufficient_paper_days: {paper_days} < {self.min_paper_days}",
                "required": [
                    f"paper_days >= {self.min_paper_days} (current: {paper_days})",
                ],
            }

        # Guard 2: ablation flag positive
        if self.require_positive_ablation and not ablation_positive():
            return {
                "allowed": False,
                "reason": "negative_ablation",
                "required": ["ablation_positive >= 1"],
            }

        # Guard 3: Alpaca credentials present
        if not self.alpaca_api_key or not self.alpaca_secret_key:
            return {
                "allowed": False,
                "reason": "missing_alpaca_credentials",
                "required": ["ALPACA_API_KEY and ALPACA_SECRET_KEY set"],
            }

        # Guard 4: live mode explicitly enabled
        if self.trading_mode == "live" and not self.allow_live_auto_execute:
            return {
                "allowed": False,
                "reason": "live_mode_disabled",
                "required": ["FIRM_ALLOW_LIVE_AUTO_EXECUTE=true"],
            }

        return {"allowed": True, "reason": None, "required": []}


def live_mode() -> bool:
    """
    Determine whether live trading mode is allowed under current env.

    Returns False when no Alpaca keys OR paper_trading_days < 60.
    """
    cfg = FIRM_CONFIG
    # LIVE_MODE env var can override — but paper-days guard always applies
    mode_ok = cfg.live_mode_env == "1" or cfg.allow_live_auto_execute
    keys_ok = bool(cfg.alpaca_api_key and cfg.alpaca_secret_key)
    days_ok = cfg.paper_trading_days >= cfg.min_paper_days
    return bool(mode_ok and keys_ok and days_ok)


def paper_trading_days_count() -> int:
    """
    Count paper-executed fills in firm.db.

    Returns:
        int: Number of executions with status=filled and mode=paper.
    """
    from firm.storage.db import FirmDB
    try:
        db = FirmDB()
        rows = db.list_executions()
        count = 0
        for row in rows:
            if row.get("status") == "filled" and row.get("mode") == "paper":
                count += 1
        return count
    except Exception:
        return 0


def ablation_positive() -> bool:
    """
    Read ablation flag from firm.db lessons table (reviewer source).

    Returns:
        bool: True if any lesson with source='reviewer' indicates a positive ablation.
    """
    from firm.storage.db import FirmDB
    try:
        db = FirmDB()
        rows = db.recent_lessons(100)
        # lessons are content strings; parse for ablation flag
        for content in rows:
            if "ablation" in content.lower():
                if "positive" in content.lower() or "+" in content:
                    return True
                if "negative" in content.lower():
                    return False
        return False
    except Exception:
        return False


# Module-level convenience aliases
FIRM_CONFIG = FirmConfig.from_merged()
config = FIRM_CONFIG


def can_auto_execute() -> dict:
    """
    Top-level function to check auto-execution eligibility.

    Returns:
        dict: {"allowed": bool, "reason": str | None, "required": list[str]}
    """
    return FIRM_CONFIG.can_auto_execute()


def check_llm_budget() -> dict:
    """Check whether today's LLM spend is under the daily cap.

    Returns:
        dict: {"allowed": bool, "reason": str | None}
            If allowed is False, reason describes the exceeding condition.
    """
    from firm.storage.db import FirmDB

    cfg = FIRM_CONFIG
    try:
        db = FirmDB()
        today = datetime.now().strftime("%Y-%m-%d")
        rows = db.list_llm_calls(day=today)
        today_total = sum(float(r.get("cost_usd", 0) or 0) for r in rows)
    except Exception:
        return {"allowed": True, "reason": None}

    if today_total >= cfg.llm_cost_cap_daily:
        return {
            "allowed": False,
            "reason": f"daily cap exceeded: ${today_total:.2f} >= ${cfg.llm_cost_cap_daily:.2f}",
        }
    return {"allowed": True, "reason": None}


def reload_firm_config() -> FirmConfig:
    """Reload merged config in-place so existing FIRM_CONFIG imports stay valid."""
    merged = FirmConfig.from_merged()
    for f in fields(FirmConfig):
        setattr(FIRM_CONFIG, f.name, getattr(merged, f.name))
    return FIRM_CONFIG
