"""策略引擎总控 — 融合所有子顾问的建议并输出最终结果。"""

from __future__ import annotations

import logging
from typing import Any

from game.state import GameState
from strategy.economy import EconomyAdvisor
from strategy.composition import CompositionAdvisor
from strategy.items import ItemAdvisor

logger = logging.getLogger(__name__)


class StrategyEngine:
    """汇总各个分析模块的结果。"""

    def __init__(self) -> None:
        self.economy = EconomyAdvisor()
        self.comp = CompositionAdvisor()
        self.items = ItemAdvisor()

    def advise(self, state: GameState) -> dict[str, Any]:
        """按优先级合并并返回所有建议。"""
        tips = []

        tips.extend(self.economy.advise(state))
        tips.extend(self.comp.advise(state))
        tips.extend(self.items.advise(state))

        # 优先级从高到低排序
        tips.sort(key=lambda a: -a.priority)

        advice_dicts = [
            {
                "category": a.category,
                "priority": a.priority,
                "message": a.message,
                "detail": a.detail,
            }
            for a in tips
        ]

        logger.info("生成了 %d 条策略建议", len(advice_dicts))
        return {
            "advice": advice_dicts
        }
