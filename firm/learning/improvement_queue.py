"""Generates actionable improvement items from ablation deltas."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from firm.storage.db import FirmDB


@dataclass
class ImprovementItem:
    category: str
    description: str
    priority: int  # 1 (high) to 3 (low)
    source_metric: str


def generate_improvements(ablation_summary: dict[str, Any]) -> list[ImprovementItem]:
    """Generate improvements based on ablation results."""
    improvements: list[ImprovementItem] = []
    
    # Example logic: if quant outperforms hybrid significantly
    if ablation_summary.get("quant_score", 0) > ablation_summary.get("fused_score", 0) + 0.1:
        improvements.append(
            ImprovementItem(
                category="fusion",
                description="Quant signal strongly outperforms hybrid; review signal weightings.",
                priority=1,
                source_metric="quant_vs_fused",
            )
        )
        
    return improvements


def queue_improvements(items: list[ImprovementItem]) -> int:
    """Persist improvements to the lessons table."""
    db = FirmDB()
    count = 0
    for item in items:
        lesson = f"[{item.category.upper()} | P{item.priority}] {item.description} (Metric: {item.source_metric})"
        db.save_lesson(lesson, source="improvement_queue")
        count += 1
    return count
