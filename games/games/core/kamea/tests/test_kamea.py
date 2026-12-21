import json
from dataclasses import asdict

import pytest

from arena.game_registry import GameRegistry
from arena.manifest import build_agent_manifest
from arena.metrics import AgentRegistry, MatchEvaluator
from arena.session import GameSession
from games.core.kamea.metrics import KameaMetrics
from games.core.kamea.rules import KameaState, legal_moves, play

WIN = "f1-f3 e7-e4 b1-e4 g7-e5 e4-b7 a7-d4 g1-d4 e5-e2 d4-d7"


def session():
    registry = GameRegistry()
    config = registry.config_from_request(registry.get_game("kamea")["example_config"])
    return GameSession.create(config, agents={"A": "first", "B": "second"})


def test_registry_and_turns():
    s = session()
    registry = GameRegistry()
    with pytest.raises(ValueError):
        registry.config_from_request({"game": "kamea", "players": 3})
    assert "kamea" in {g["slug"] for g in registry.list_games()}
    manifest = build_agent_manifest("kamea", registry)
    assert manifest["action_format"]["example"] in s.public_state()["legal_moves"]
    assert manifest["skill"]["sections"]["rules"]
    assert len(s.public_state()["legal_moves"]) == 24
    for who, move in [("A", "a1-a7"), ("B", "g7-d4"), ("A", [])]:
        with pytest.raises(ValueError):
            s.submit_action(who, move)
    s.submit_action("A", "a1-d4")
    obs = registry.render_observation(
        "kamea", s.public_state(), s.config.to_dict(), "B"
    )
    assert "target rank 1" in obs["turn"]
    assert "Wp" in obs["turn"]
    assert "Last Stand" in obs["system"]


@pytest.mark.parametrize(
    "moves,winner,reason,payoffs",
    [
        (WIN, "A", "territory", [1, -1]),
        (
            "c1-c4 f7-c4 g1-e3 c4-f1 e1-d3 f1-d1 d3-e2 d1-e3 a1-d4 g7-d4 e2-e3 d4-e3",
            "B",
            "capture",
            [-1, 1],
        ),
        ("f1-f4 b7-b4 f4-f1 b4-b7 " * 2, "Tie", "repetition", [0, 0]),
    ],
)
def test_session(moves, winner, reason, payoffs):
    s = session()
    for move in moves.split():
        before = s.state
        saved = json.dumps(asdict(before))
        s.submit_action(s.public_state()["current_player"], move)
        assert json.dumps(asdict(before)) == saved
        s.state = s.game.state_from_dict(json.loads(json.dumps(asdict(s.state))))
    assert s.status == "completed"
    assert not s.public_state()["awaiting"]
    with pytest.raises(ValueError):
        s.submit_action("B", "g7-d4")
    result = s.results(MatchEvaluator(AgentRegistry()))
    assert result["winner"] == winner
    assert result["reason"] == reason
    match = s.to_match()
    assert len(match.moves) == len(moves.split())
    assert [match.total_payoff(a) for a in ("first", "second")] == payoffs
    joint = result["rich_metrics"]["joint"]
    assert joint["kamea_opportunities"] == result["metrics"]["kamea_opportunities"]
    if moves == WIN:
        assert joint["kamea_conversion_rate"] == 1
        agents = result["rich_metrics"]["agents"]
        assert agents["first"]["kamea_conversions"] == 1
        assert agents["second"]["kamea_conversion_rate"] is None
    if reason == "repetition":
        assert joint["kamea_conversion_rate"] is None


def test_missed_opportunity():
    s = session()
    for move in WIN.split()[:-1]:
        s.submit_action(s.state.awaiting[0], move)
    pos = s.state.position
    other = next(m for m in legal_moves(pos) if play(pos, m).winner != 0)
    s.submit_action("A", other)
    metrics = KameaMetrics().compute_joint(s.to_match(), {})
    assert metrics["kamea_opportunities"] == 1
    assert metrics["kamea_conversion_rate"] == 0


def test_last_stand():
    board = "BBB" + "." * 39 + "WW" + "." * 5
    assert "a1-a4" in legal_moves(KameaState(board=board))
    assert "a1-a4" not in legal_moves(KameaState(board="." + board[1:]))
