# cortex/agent/executor.py

import logging
from dataclasses import dataclass, field
from typing import List
from cortex.interfaces.llm import TextGenerator
from cortex.interfaces.tools import BaseTool
from cortex.agent.planner import AgentPlanner
from cortex.agent.evaluator import ResultEvaluator
from cortex.agent.memory import ConversationMemory

@dataclass
class ExecutionTrace:
    steps: list = field(default_factory=list)
    plan_revisions: int = 0
    total_tool_calls: int = 0
    final_strategy: str = ""

class AgentExecutor:
    """
    DIP: Depends only on interfaces — TextGenerator, BaseTool.
    SRP: Coordinates plan execution. Doesn't plan or evaluate.
    """

    def __init__(self, planner: AgentPlanner, evaluator: ResultEvaluator,
                 tools: dict[str, BaseTool], generator: TextGenerator,
                 memory: ConversationMemory, max_replans: int = 2):
        self.planner = planner
        self.evaluator = evaluator
        self.tools = tools
        self.generator = generator
        self.memory = memory
        self.max_replans = max_replans
        self.logger = logging.getLogger("cortex.agent")

    def run(self, query: str) -> tuple[str, ExecutionTrace]:
        context = self.memory.get_recent_context()
        plan = self.planner.create_plan(query, context)
        trace = ExecutionTrace(final_strategy=plan.overall_strategy)

        completed = []
        all_sources = []
        replan_count = 0

        for step in plan.steps:
            if step.tool == "respond":
                break
            if step.tool not in self.tools:
                self.logger.warning(f"Unknown tool: {step.tool}")
                continue

            self.logger.info(f"Step {step.step_number}: {step.tool}")
            input_text = self._resolve_references(step.input_text, completed)
            result = self.tools[step.tool].execute(input_text)

            step_record = {
                "step": step.step_number, "tool": step.tool,
                "input": input_text, "result": result.data,
                "success": result.success, "reasoning": step.reasoning
            }
            completed.append(step_record)
            trace.steps.append(step_record)
            trace.total_tool_calls += 1
            all_sources.extend(result.source_documents)

            # Self-correction
            evaluation = self.evaluator.evaluate(query, step.tool, result.data)
            if evaluation['rating'] == 'POOR' and replan_count < self.max_replans:
                self.logger.info(f"Poor result — replanning ({replan_count + 1})")
                plan = self.planner.replan(query, completed, evaluation['suggestion'])
                replan_count += 1
                trace.plan_revisions = replan_count

        response = self._synthesize(query, completed, list(set(all_sources)))
        self.memory.add(query, response)
        return response, trace

    def _synthesize(self, query: str, steps: list, sources: list) -> str:
        gathered = "\n\n".join(
            f"[From {s['tool']}]: {s['result'][:500]}" for s in steps if s['success']
        )
        return self.generator.generate(f"""Synthesize an answer from gathered information.

Question: {query}
Information: {gathered}

Rules: Answer directly, cite sources like [Source: filename], acknowledge gaps.
Sources: {', '.join(s for s in sources if s)}""")

    def _resolve_references(self, input_text: str, completed: list) -> str:
        for step in completed:
            if f"step {step['step']}" in input_text.lower():
                input_text += f"\n\nFrom step {step['step']}: {step['result'][:300]}"
        return input_text