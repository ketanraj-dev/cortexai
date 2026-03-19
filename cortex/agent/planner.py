# cortex/agent/planner.py

import json
from typing import List
from dataclasses import dataclass
from cortex.interfaces.llm import TextGenerator
from cortex.interfaces.tools import BaseTool

@dataclass
class PlanStep:
    step_number: int
    tool: str
    input_text: str
    reasoning: str
    depends_on: List[int]

@dataclass
class Plan:
    steps: List[PlanStep]
    overall_strategy: str

class AgentPlanner:
    """
    DIP: Depends on TextGenerator interface and BaseTool interface.
    Does not know which LLM or which tools are concrete.
    """

    def __init__(self, generator: TextGenerator, tools: dict[str, BaseTool]):
        self.generator = generator
        self.tools = tools

    def create_plan(self, query: str, context: str = "") -> Plan:
        tool_descriptions = "\n".join(t.to_prompt_description() for t in self.tools.values())

        prompt = f"""You are the planning engine of Cortex, an AI knowledge agent.

AVAILABLE TOOLS:
{tool_descriptions}

USER'S QUESTION: {query}
CONTEXT: {context or "None"}

Create a plan as JSON:
{{
    "overall_strategy": "Brief approach description",
    "steps": [
        {{"step_number": 1, "tool": "tool_name", "input": "tool input",
          "reasoning": "why this step", "depends_on": []}}
    ]
}}

RULES:
- 1-6 steps. Simple = 1-2, complex = more.
- Last step should synthesize findings via "respond" tool.
- For connections, include "find_connections".
- For past discussions, include "recall_conversation".
- For saving insights, include "write_note"."""

        response = self.generator.generate_structured(prompt)
        return self._parse_plan(response, query)

    def replan(self, query: str, completed_steps: list, evaluation: str) -> Plan:
        completed_summary = "\n".join(
            f"Step {s['step']}: {s['tool']} → {s['result'][:200]}" for s in completed_steps
        )
        prompt = f"""Your plan didn't work. Create a REVISED plan.

Question: {query}
Completed steps: {completed_summary}
Problem: {evaluation}

Create a new JSON plan with a different approach."""

        response = self.generator.generate_structured(prompt)
        return self._parse_plan(response, query)

    def _parse_plan(self, response: str, fallback_query: str) -> Plan:
        try:
            data = json.loads(response)
            steps = [PlanStep(
                step_number=s['step_number'], tool=s['tool'],
                input_text=s['input'], reasoning=s['reasoning'],
                depends_on=s.get('depends_on', [])
            ) for s in data['steps']]
            return Plan(steps=steps, overall_strategy=data.get('overall_strategy', ''))
        except (json.JSONDecodeError, KeyError):
            return Plan(
                steps=[
                    PlanStep(1, "search_knowledge", fallback_query, "Fallback search", []),
                    PlanStep(2, "respond", "", "Respond with findings", [1])
                ],
                overall_strategy="Fallback: simple search"
            )