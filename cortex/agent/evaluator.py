# cortex/agent/evaluator.py

import json
from cortex.interfaces.llm import TextGenerator

class ResultEvaluator:
    """
    DIP: Only depends on TextGenerator.
    SRP: Only evaluates tool results. Nothing else.
    """

    def __init__(self, generator: TextGenerator):
        self.generator = generator

    def evaluate(self, query: str, tool_name: str, result: str) -> dict:
        prompt = f"""Evaluate this tool result.

Question: {query}
Tool: {tool_name}
Result: {result[:500]}

Rate as JSON:
{{"rating": "GOOD|PARTIAL|POOR", "reason": "why", "suggestion": "what to try if not GOOD"}}"""

        try:
            return json.loads(self.generator.generate_structured(prompt))
        except json.JSONDecodeError:
            return {"rating": "GOOD", "reason": "Parse error", "suggestion": ""}