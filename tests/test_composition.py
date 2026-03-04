import pytest

from game.state import GameState, GamePhase, PlayerState, ChampionInfo
from strategy.composition import CompositionAdvisor


def test_advise_composition_core_trait():
    advisor = CompositionAdvisor()
    state = GameState(
        phase=GamePhase.PLANNING,
        stage="3-1",
        player=PlayerState(level=5, gold=20, hp=80, streak=0),
        board=[
            ChampionInfo(name="Jinx", star=1, items=[]),
            ChampionInfo(name="Vi", star=1, items=[])
        ],
        bench=[],
        shop=[],
        traits={"Zaun": 2, "Enforcer": 1}
    )
    
    tips = advisor.advise(state)
    assert any("核心羁绊确定为 [Zaun]" in t.message for t in tips)

def test_advise_composition_almost_two_star():
    advisor = CompositionAdvisor()
    state = GameState(
        phase=GamePhase.PLANNING,
        stage="2-1",
        player=PlayerState(level=3, gold=10, hp=100, streak=0),
        board=[
            ChampionInfo(name="Jinx", star=1, items=[])
        ],
        bench=[
            ChampionInfo(name="Jinx", star=1, items=[])
        ],
        shop=[],
        traits={}
    )
    
    tips = advisor.advise(state)
    assert any("【Jinx】 听牌" in t.message for t in tips)
