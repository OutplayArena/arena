"""Kamea engine entry points for GameRegistry."""

from .config import KameaConfig, config_from_dict
from .engine import KameaGame
from .metrics import KameaMetrics

__all__ = [
    "KameaConfig",
    "KameaGame",
    "KameaMetrics",
    "config_from_dict",
    "game_from_config",
]


def game_from_config(config):
    return KameaGame.from_config(config)
