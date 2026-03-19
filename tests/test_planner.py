# tests/test_planner.py

"""
DIP makes testing clean:
- No API keys
- No database
- No Ollama
- Fast, deterministic tests
"""

import json
from cortex.agent.planner import AgentPlanner
from cortex.agent.tools.search_tool import SearchKnowledgeTool
from tests.mocks.mock_generator import MockGenerator

def test_planner_creates_multi_step_plan():
    mock_gen = MockGenerator(responses={
        "planning engine": json.dumps({
            "overall_strategy": "Search then summarize",
            "steps": [
                {"step_number": 1, "tool": "search_knowledge",
                 "input": "test query", "reasoning": "find info", "depends_on": []},
                {"step_number": 2, "tool": "respond",
                 "input": "", "reasoning": "synthesize", "depends_on": [1]}
            ]
        })
    })

    planner = AgentPlanner(generator=mock_gen, tools={})
    plan = planner.create_plan("What do I know about Python?")

    assert len(plan.steps) == 2
    assert plan.steps[0].tool == "search_knowledge"
    assert plan.steps[1].tool == "respond"
    assert plan.overall_strategy == "Search then summarize"


def test_planner_falls_back_on_parse_error():
    mock_gen = MockGenerator(responses={"planning engine": "invalid json!!!"})
    planner = AgentPlanner(generator=mock_gen, tools={})
    plan = planner.create_plan("test query")

    # Should get fallback plan
    assert len(plan.steps) == 2
    assert plan.steps[0].tool == "search_knowledge"
    assert plan.overall_strategy == "Fallback: simple search"