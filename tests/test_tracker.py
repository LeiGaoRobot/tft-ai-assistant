import pytest

from game.state import GameState, GamePhase, PlayerState, ChampionInfo
from game.tracker import StateTracker

def test_tracker_initial_update():
    tracker = StateTracker()
    state1 = GameState(
        phase=GamePhase.PLANNING, stage="2-1",
        player=PlayerState(hp=100, gold=10, level=4), board=[ChampionInfo(name="Ahri")]
    )
    res = tracker.update(state1)
    assert res is not None
    assert res.player.hp == 100
    assert len(res.board) == 1

def test_tracker_ignore_hp_increase():
    tracker = StateTracker()
    state1 = GameState(
        phase=GamePhase.PLANNING, stage="2-1",
        player=PlayerState(hp=90, gold=10, level=4)
    )
    tracker.update(state1)
    
    # HP goes up without stage change -> likely OCR error, ignore HP update
    state2 = GameState(
        phase=GamePhase.PLANNING, stage="2-1",
        player=PlayerState(hp=95, gold=15, level=4)
    )
    res = tracker.update(state2)
    assert res.player.hp == 90 # Ignored the 95
    assert res.player.gold == 15 # Gold updated

def test_tracker_board_occlusion():
    tracker = StateTracker()
    board1 = [ChampionInfo(name=f"Champ_{i}") for i in range(5)]
    state1 = GameState(phase=GamePhase.PVP, board=board1)
    tracker.update(state1)
    
    # Suddenly only 1 champ (difference > 3), likely occlusion
    board2 = [ChampionInfo(name="Champ_0")]
    state2 = GameState(phase=GamePhase.PVP, board=board2)
    res = tracker.update(state2)
    
    assert len(res.board) == 5 # Should keep the old board

