"""经济建议引擎 — 根据游戏状态给出存钱/升级/搜索建议。"""

from __future__ import annotations

from dataclasses import dataclass, field
from game.state import GamePhase, GameState


@dataclass
class Advice:
    """一条建议。"""
    category: str          # economy / comp / item / position
    priority: int          # 1-5, 5 最高
    message: str
    detail: str = ""


class EconomyAdvisor:
    """基于 TFT 通用经济理论提供建议。"""

    # 标准升级节奏（关键等级 → 建议回合）
    LEVEL_TIMING = {
        4: "2-1",
        5: "2-5",
        6: "3-2",
        7: "4-1",
        8: "4-5",
        9: "5-1",
    }

    def advise(self, state: GameState) -> list[Advice]:
        """根据当前状态生成经济建议列表。"""
        tips: list[Advice] = []

        if state.phase == GamePhase.UNKNOWN:
            return tips

        p = state.player

        # ── 存钱建议 ──
        if p.gold < 10 and state.stage and self._stage_to_num(state.stage) < 3.5:
            tips.append(Advice(
                category="economy",
                priority=4,
                message="尽量存钱到 50 吃利息",
                detail=f"当前 {p.gold} 金币，每 10 金币每回合 +1 利息，上限 5",
            ))

        if p.gold >= 50:
            tips.append(Advice(
                category="economy",
                priority=3,
                message="已达 50 金币利息上限，多余金币可用于升级或搜索",
            ))

        # ── 升级建议 ──
        stage_num = self._stage_to_num(state.stage) if state.stage else 0
        next_level = p.level + 1
        if next_level in self.LEVEL_TIMING:
            target_stage = self._stage_to_num(self.LEVEL_TIMING[next_level])
            if stage_num >= target_stage - 0.3 and p.gold >= 4 * (next_level - p.level):
                tips.append(Advice(
                    category="economy",
                    priority=5,
                    message=f"建议升到 {next_level} 级",
                    detail=f"标准节奏在 {self.LEVEL_TIMING[next_level]} 升 {next_level} 级",
                ))

        # ── 搜索建议 ──
        if p.hp <= 30 and p.gold >= 20:
            tips.append(Advice(
                category="economy",
                priority=5,
                message="⚠️ 血量危险！建议 All-in 搜索补阵容",
                detail=f"剩余 {p.hp} HP，必须增强阵容",
            ))

        if stage_num >= 4.0 and p.level >= 7 and p.gold >= 30:
            tips.append(Advice(
                category="economy",
                priority=3,
                message="可以适当搜索关键升星棋子",
            ))

        # ── 连败/连胜管理 ──
        if state.player.streak <= -3:
            tips.append(Advice(
                category="economy",
                priority=3,
                message=f"当前 {abs(state.player.streak)} 连败，连败利息可观",
                detail="如果阵容不够强，可以继续摆烂吃连败金币",
            ))
        elif state.player.streak >= 3:
            tips.append(Advice(
                category="economy",
                priority=3,
                message=f"🔥 {state.player.streak} 连胜！尽量保持连胜",
                detail="连胜额外金币 +1~3，打断很亏",
            ))

        return sorted(tips, key=lambda a: -a.priority)

    @staticmethod
    def _stage_to_num(stage: str) -> float:
        """将 '3-2' 转为 3.2 方便比较。"""
        try:
            parts = stage.split("-")
            return float(parts[0]) + float(parts[1]) / 10
        except (ValueError, IndexError):
            return 0.0
