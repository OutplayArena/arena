"""One-step terminal decisions measured on the actual path of play."""

from arena.game_components.game_metrics import GameMetrics
from arena.metrics.extension import GameMetricsExtension

from .rules import KameaState, legal_moves, play


def _measure(sequence, agent=None):
    position = KameaState()
    opportunities = conversions = 0
    for player, action in sequence:
        legal = legal_moves(position)
        if action not in legal:
            # A partial or malformed trace cannot support a conversion statistic.
            return {}
        after = play(position, action)
        if agent is None or player == agent:
            won = after.winner == position.current_player
            if won or any(
                play(position, move).winner == position.current_player for move in legal
            ):
                opportunities += 1
                conversions += int(won)
        position = after
    return {
        "kamea_opportunities": opportunities,
        "kamea_conversions": conversions,
        "kamea_conversion_rate": conversions / opportunities if opportunities else None,
    }


def _sequence(match):
    return [
        (move.agent_id, move.action)
        for move in sorted(match.moves, key=lambda m: m.round_number)
    ]


class KameaMetrics(GameMetrics, GameMetricsExtension):
    def compute(self, history, total_scores):
        return {
            "total_payoff": dict(total_scores),
            "steps_played": len(history),
            **_measure((row["player"], row["action"]) for row in history),
        }

    def compute_joint(self, match, config):
        return _measure(_sequence(match))

    def compute_agent(self, match, agent_id, config, joint):
        return _measure(_sequence(match), agent_id)
