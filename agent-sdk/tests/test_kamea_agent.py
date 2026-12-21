import pytest

from outplayarena_sdk.base import LLMConfig
from outplayarena_sdk.registry import get_agent_class


def test_kamea_agent():
    agent_cls = get_agent_class("kamea")
    agent = agent_cls(
        "A", "test", "http://localhost", LLMConfig("mock", "test"), session_id="test"
    )
    state = {"legal_moves": ["a1-d4", "c1-c3"]}
    assert agent.parse_action(" C1-C3 ", state) == "c1-c3"
    assert agent.parse_action('"a1-d4"', state) == "a1-d4"
    assert agent.parse_action('{"action":"a1-d4"}', state) == "a1-d4"
    with pytest.raises(ValueError):
        agent.parse_action("c1-c7", state)
