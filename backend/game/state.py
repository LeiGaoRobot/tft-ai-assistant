"""游戏状态数据模型 — 用 Pydantic 定义 TFT 的全部可观测信息。"""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class GamePhase(str, Enum):
    """游戏阶段。"""
    CAROUSEL = "carousel"      # 选秀
    PVE = "pve"                # 打野（PVE）
    PVP = "pvp"                # 对战
    PLANNING = "planning"      # 备战期
    UNKNOWN = "unknown"


class ChampionInfo(BaseModel):
    """棋盘上的一枚棋子。"""
    name: str                                  # 英雄名
    star: int = 1                              # 星级 1-3
    items: list[str] = Field(default_factory=list)   # 已装备物品
    position: Optional[tuple[int, int]] = None # 行列坐标 (row, col)


class ShopChampion(BaseModel):
    """商店中的英雄。"""
    name: str
    cost: int = 1     # 费用 1-5
    bought: bool = False


class PlayerState(BaseModel):
    """当前玩家状态。"""
    level: int = 1
    gold: int = 0
    hp: int = 100
    streak: int = 0              # 正数=连胜, 负数=连败
    xp: Optional[str] = None    # 例如 "2/6"


class GameState(BaseModel):
    """一帧完整的游戏状态快照。"""
    phase: GamePhase = GamePhase.UNKNOWN
    stage: Optional[str] = None        # 例如 "3-2"
    round_in_stage: Optional[int] = None

    player: PlayerState = Field(default_factory=PlayerState)
    board: list[ChampionInfo] = Field(default_factory=list)
    bench: list[ChampionInfo] = Field(default_factory=list)
    shop: list[ShopChampion] = Field(default_factory=list)
    traits: dict[str, int] = Field(default_factory=dict)  # 羁绊名 -> 激活数量

    opponents_visible: list[str] = Field(default_factory=list)  # 可见对手名单

    raw_text: Optional[str] = None  # AI 返回的原始文本（调试用）

    @property
    def board_value(self) -> int:
        """棋盘上棋子的总费用（粗略估算）。"""
        return sum(c.star for c in self.board)

    @property
    def total_units(self) -> int:
        return len(self.board)
