"""Tracks performance deltas for quant-only vs hybrid strategies."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any
from datetime import datetime
from firm.storage.db import FirmDB

@dataclass
class AblationSnapshot:
    date: str
    ticker: str
    quant_score: float
    llm_score: float
    fused_score: float
    regime: str
    spy_return: float

def record_ablation(snapshot: AblationSnapshot) -> int:
    """Persist ablation snapshot to DB."""
    db = FirmDB()
    return db.save_ablation_snapshot(snapshot.__dict__)

def weekly_ablation_summary(days: int = 7) -> dict[str, Any]:
    """Summarize ablation snapshots."""
    db = FirmDB()
    snapshots = db.list_ablation_snapshots(days=days)
    if not snapshots:
        return {"quant_score": 0.0, "llm_score": 0.0, "fused_score": 0.0}
        
    avg_quant = sum(s["quant_score"] for s in snapshots) / len(snapshots)
    avg_llm = sum(s["llm_score"] for s in snapshots) / len(snapshots)
    avg_fused = sum(s["fused_score"] for s in snapshots) / len(snapshots)
    
    return {
        "quant_score": avg_quant,
        "llm_score": avg_llm,
        "fused_score": avg_fused
    }
