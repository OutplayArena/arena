from dataclasses import dataclass, field
import re

from arena.game_engine import GameEngine

from .metrics import KameaMetrics
from .rules import RULES, KameaState, _render, legal_moves, play


@dataclass(frozen=True)
class SessionState:
    position: KameaState = field(default_factory=KameaState)
    history: list[dict] = field(default_factory=list)
    phase: str = "playing"
    awaiting: list[str] = field(default_factory=lambda: ["A"])
    round_number: int = 1


def _scores(position):
    payoff = {None: 0, 0: 1, 1: -1}[position.winner]
    return {"A": payoff, "B": -payoff}


class KameaGame(GameEngine):
    @classmethod
    def from_config(cls, config):
        return cls()

    def initial_state(self):
        return SessionState()

    def state_from_dict(self, d):
        return SessionState(**{**d, "position": KameaState(**d["position"])})

    def validate_action(self, action):
        return (
            isinstance(action, str)
            and re.fullmatch(r"[a-g][1-7]-[a-g][1-7]", action) is not None
        )

    def validate_player_action(self, state, player, action):
        if player not in state.awaiting:
            raise ValueError("This player cannot act now")
        if not self.validate_action(action) or action not in legal_moves(
            state.position
        ):
            raise ValueError("Expected a legal source-destination move")
        return True

    def apply_action(self, state, player, action):
        self.validate_player_action(state, player, action)
        position = play(state.position, action)
        scores = _scores(position)
        history = [
            *state.history,
            {
                "round": position.ply,
                "player": player,
                "action": action,
                "actions": {player: action},
                "scores": {player: scores[player]},
                "total_scores": scores,
            },
        ]
        if position.reason:
            # Session.to_match credits only players who acted on a given turn.
            # Credit the other seat on its last real move, without a fictitious pass.
            other = "B" if player == "A" else "A"
            history[-2] = {**history[-2], "scores": {other: scores[other]}}
            return SessionState(position, history, "complete", [], position.ply)
        return SessionState(
            position,
            history,
            "playing",
            ["AB"[position.current_player]],
            position.ply + 1,
        )

    def is_terminal(self, state):
        return state.phase == "complete"

    def compute_results(self, state, session_id=None, config_hash=None):
        if not self.is_terminal(state):
            raise ValueError("Game is still in progress")
        scores = _scores(state.position)
        return {
            "session_id": session_id,
            "config_hash": config_hash,
            "winner": {0: "A", 1: "B", None: "Tie"}[state.position.winner],
            "total_scores": scores,
            "reason": state.position.reason,
            "history": state.history,
            "metrics": KameaMetrics().compute(state.history, scores),
        }

    def public_state(self, state, config, session_id, config_hash):
        p = state.position
        return {
            "game": "kamea",
            "session_id": session_id,
            "config_hash": config_hash,
            "phase": state.phase,
            "round_number": state.round_number,
            "current_player": state.awaiting[0] if state.awaiting else None,
            "awaiting": list(state.awaiting),
            "total_scores": _scores(p),
            "board": _render(p.board),
            "rules": RULES,
            "system_prompt": config.system_prompt,
            "moves": [entry["action"] for entry in state.history],
            "legal_moves": legal_moves(p),
            "reason": p.reason,
        }
