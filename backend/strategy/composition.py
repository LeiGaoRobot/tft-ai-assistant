"""阵容构建建议引擎 — 分析羁绊和已拥有棋子，在此基础上给出过渡/成型建议。"""

from __future__ import annotations

from game.state import GameState
from strategy.economy import Advice


class CompositionAdvisor:
    """提供阵容搭配建议。"""

    def advise(self, state: GameState) -> list[Advice]:
        tips: list[Advice] = []
        if not state.board:
            return tips

        # 根据当前羁绊给出一些通用建议
        active_traits = sorted(
            [(name, level) for name, level in state.traits.items()],
            key=lambda x: -x[1]
        )

        if active_traits:
            top_trait = active_traits[0][0]
            tips.append(Advice(
                category="comp",
                priority=3,
                message=f"核心羁绊确定为 [{top_trait}]",
                detail=f"当前最高层级羁绊为 {top_trait}，建议围绕此羁绊搜寻相关牌。"
            ))

        # 分析听牌（两星差一张可升三星，或一星差一两张可升两星）
        champ_counts = {}
        for c in state.board + state.bench:
            if c.star == 1:
                champ_counts[c.name] = champ_counts.get(c.name, 0) + 1

        for name, count in champ_counts.items():
            if count == 2:
                # 差一张两星
                tips.append(Advice(
                    category="comp",
                    priority=4,
                    message=f"【{name}】 听牌（差1张两星）",
                    detail="可适当留意商店，或小搜一下。"
                ))

        return tips
