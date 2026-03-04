import pytest

from game.state import GameState, GamePhase, PlayerState, ChampionInfo
from strategy.items import ItemAdvisor


def test_advise_items_on_carry():
    advisor = ItemAdvisor()
    state = GameState(
        phase=GamePhase.PLANNING,
        stage="4-1",
        player=PlayerState(level=7, gold=50, hp=60, streak=0),
        board=[
            ChampionInfo(name="Jinx", star=2, items=["Infinity Edge", "Last Whisper"]),
            ChampionInfo(name="Vi", star=1, items=[])
        ],
        bench=[],
        shop=[],
        traits={}
    )
    
    tips = advisor.advise(state)
    assert any("装备未满" in t.message and "Jinx" in t.message for t in tips)

def test_advise_items_full_carry():
    advisor = ItemAdvisor()
    state = GameState(
        phase=GamePhase.PLANNING,
        stage="4-1",
        player=PlayerState(level=7, gold=50, hp=60, streak=0),
        board=[
            ChampionInfo(name="Jinx", star=2, items=["Infinity Edge", "Last Whisper", "Giant Slayer"])
        ],
        bench=[],
        shop=[],
        traits={}
    )
    
    tips = advisor.advise(state)
    assert not any("装备未满" in t.message for t in tips)
