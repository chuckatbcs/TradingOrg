"""Optional Discord webhook notifications."""

from __future__ import annotations

import logging
import sys

import requests

from firm.config import FIRM_CONFIG

logger = logging.getLogger(__name__)


def send_discord_alert(message: str, *, color: int = 0x2F81F7) -> bool:
    """Send a Discord alert; log to stderr if the webhook is missing."""
    url = FIRM_CONFIG.discord_webhook_url
    if not url:
        print("[discord] webhook missing - alert not sent: " + str(message), file=sys.stderr)
        logger.warning("discord webhook missing - alert not sent: %s", message)
        return False
    payload = {"embeds": [{"title": "Firm Alert", "description": str(message)[:4000], "color": color}]}
    try:
        resp = requests.post(url, json=payload, timeout=10)
        resp.raise_for_status()
        return True
    except Exception:
        logger.exception("discord notify failed")
        print("[discord] notify failed: " + str(message), file=sys.stderr)
        return False


def notify(title: str, body: str, *, color: int = 0x2F81F7) -> bool:
    """Post a Discord embed if DISCORD_WEBHOOK_URL is set."""
    url = FIRM_CONFIG.discord_webhook_url
    if not url:
        msg = title + chr(10) + body
        print("[discord] webhook missing - alert not sent: " + msg, file=sys.stderr)
        logger.warning("discord webhook missing - alert not sent: %s", msg)
        return False
    message = title + chr(10) + body
    return send_discord_alert(message, color=color)


def notify_fused_signal(ticker: str, fused_pass: bool, score: float, blockers: list[str]) -> bool:
    status = "PASS" if fused_pass else "BLOCKED"
    color = 0x3FB950 if fused_pass else 0xF85149
    body = "**" + ticker + "** fused_score=" + format(score, ".3f") + chr(10)
    if blockers:
        body += "Blockers: " + "; ".join(blockers[:5])
    return notify("Firm Signal " + status, body, color=color)


def notify_execution(ticker: str, side: str, qty: float, status: str, reason: str = "") -> bool:
    color = 0x3FB950 if status == "placed" else 0xD29922
    body = side.upper() + " " + str(qty) + " " + ticker + " - " + status
    if reason:
        body += chr(10) + reason
    return notify("Firm Execution", body, color=color)
