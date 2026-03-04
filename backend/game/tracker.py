"""游戏状态追踪与合并 — 防止单张截图识别错误导致的突变。"""

from __future__ import annotations

import logging
from typing import Optional

from game.state import GameState, GamePhase

logger = logging.getLogger(__name__)


class StateTracker:
    """维护游戏状态，并合并新的快照平滑数据。"""

    def __init__(self) -> None:
        self.current: Optional[GameState] = None
        self._history: list[GameState] = []

    def update(self, new_state: Optional[GameState]) -> Optional[GameState]:
        """接收新的状态进行合并，返回合并后的当前状态。"""
        if not new_state:
            return self.current

        if not self.current:
            self.current = new_state
            self._history.append(new_state)
            return self.current

        # ── 重点：合并策略 ──
        # 1. 阶段 (Stage): 信任新的（除非变回退了）
        stage_updated = False
        if new_state.stage and new_state.stage != self.current.stage:
            # 简单防抖
            self.current.stage = new_state.stage
            stage_updated = True

        # 2. Phase: 直接使用新的
        if new_state.phase != GamePhase.UNKNOWN:
            self.current.phase = new_state.phase

        # 3. 玩家数值
        if new_state.player.hp > self.current.player.hp and stage_updated is False:
            pass
        else:
            self.current.player.hp = new_state.player.hp

        self.current.player.level = new_state.player.level
        self.current.player.gold = new_state.player.gold
        self.current.player.streak = new_state.player.streak
        self.current.player.xp = new_state.player.xp or self.current.player.xp

        # 4. 棋盘和备战席
        if len(new_state.board) < len(self.current.board) - 3:
            logger.warning("场上棋子数量骤减 (%d -> %d)，疑似遮挡，丢弃更新", len(self.current.board), len(new_state.board))
        else:
            self.current.board = new_state.board

        if len(new_state.bench) < len(self.current.bench) - 3:
            logger.warning("备战席数量骤减，疑似遮挡，丢弃更新")
        else:
            self.current.bench = new_state.bench

        # 5. 羁绊和商店
        if new_state.traits:
            self.current.traits = new_state.traits
        if new_state.shop:
            self.current.shop = new_state.shop

        # 存储历史
        self._history.append(new_state)
        if len(self._history) > 10:
            self._history.pop(0)

        return self.current
