import hashlib
import json
from dataclasses import asdict, dataclass

from arena.game_components.game_config import GameConfig


@dataclass(frozen=True)
class KameaConfig(GameConfig):
    game: str = "kamea"
    players: int = 2
    seed: int | None = None
    system_prompt: str = ""

    def __post_init__(self):
        if self.game != "kamea" or self.players != 2:
            raise ValueError("Kamea requires two players")

    def player_ids(self):
        return ["A", "B"]

    def to_dict(self):
        return asdict(self)

    def config_hash(self):
        canonical = json.dumps(self.to_dict(), sort_keys=True)
        return f"sha256:{hashlib.sha256(canonical.encode()).hexdigest()}"


def config_from_dict(data):
    return KameaConfig(
        game=data.get("game", "kamea"),
        players=int(data.get("players", 2)),
        seed=data.get("seed"),
        system_prompt=data.get("system_prompt") or "",
    )
