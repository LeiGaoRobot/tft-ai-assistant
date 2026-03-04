import pytest

from game.state import GameState, GamePhase, PlayerState
from strategy.economy import EconomyAdvisor


def test_advise_save_money():
    advisor = EconomyAdvisor()
    state = GameState(
        phase=GamePhase.PLANNING,
        stage="3-1",
        player=PlayerState(level=5, gold=20, hp=80, streak=0),
        board=[],
        bench=[],
        shop=[],
        traits={}
    )
    
    tips = advisor.advise(state)
    assert any("可用于升级或搜索" not in t.message for t in tips) # At 20 gold it won't suggest 50+ tip
    
    # Let's test low gold save tip
    state_low_gold = GameState(
        phase=GamePhase.PLANNING,
        stage="2-1",
        player=PlayerState(level=3, gold=5, hp=100, streak=0),
        board=[], bench=[], shop=[], traits={}
    )
    tips2 = advisor.advise(state_low_gold)
    assert any("尽量存钱" in t.message for t in tips2)

def test_advise_level_up():
    advisor = EconomyAdvisor()
    # next level 6 timing is 3-2
    state = GameState(
        phase=GamePhase.PLANNING,
        stage="3-2",
        player=PlayerState(level=5, gold=40, hp=80, streak=0),
        board=[], bench=[], shop=[], traits={}
    )
    tips = advisor.advise(state)
    assert any("建议升到 6 级" in t.message for t in tips)
