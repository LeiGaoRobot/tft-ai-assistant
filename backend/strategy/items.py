"""装备分配建议引擎 — 分析散件和成装装备，建议穿戴角色。"""

from __future__ import annotations

from game.state import GameState
from strategy.economy import Advice


class ItemAdvisor:
    """提供装备合成和分配建议。"""

    def advise(self, state: GameState) -> list[Advice]:
        tips: list[Advice] = []

        two_star_champs = [c for c in state.board if c.star >= 2]
        if not two_star_champs:
            return tips

        for c in two_star_champs:
            if c.items and len(c.items) < 3:
                tips.append(Advice(
                    category="item",
                    priority=4,
                    message=f"【{c.name}】（{c.star}星） 装备未满",
                    detail=f"已持有 {len(c.items)} 件装备，建议优先为其合神装作为核心战力。"
                ))

        return tips
