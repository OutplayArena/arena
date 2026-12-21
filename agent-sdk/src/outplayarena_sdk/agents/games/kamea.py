"""Text actions for Kamea. Authoritative legality is checked by the game."""

import json
from typing import Any

from outplayarena_sdk.base import BaseAgent
from outplayarena_sdk.registry import register


@register("kamea")
class KameaAgent(BaseAgent):
    def action_format_hint(self) -> str:
        return "One legal Kamea coordinate move, source-destination, e.g. c1-c3."

    def parse_action(self, raw_text: str, state: dict[str, Any]) -> str:
        # Tool arguments arrive JSON-encoded, plain completions as text.
        try:
            value = json.loads(raw_text)
        except json.JSONDecodeError:
            value = raw_text
        if isinstance(value, dict):
            value = value.get("action")
        move = value.strip().lower() if isinstance(value, str) else ""
        if move not in state.get("legal_moves", []):
            raise ValueError("Expected one of the displayed legal Kamea moves")
        return move
