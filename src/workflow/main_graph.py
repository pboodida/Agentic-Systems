# src/workflow/main_graph.py
from google.adk.agents import SequentialAgent, LoopAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event, EventActions
from typing import AsyncGenerator

from src.agents.planner import planner_agent
from src.agents.executor import executor_agent
from src.agents.synthesizer import synthesizer_agent
from src.agents.critique import critique_agent


class CritiqueGate(SequentialAgent):
    """Wraps critique_agent and escalates (ends the loop) on APPROVED."""

    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        async for event in critique_agent.run_async(ctx):
            yield event

        critique_response = ctx.session.state.get("critique_response", "")
        if "APPROVED" in str(critique_response).upper():
            yield Event(
                author=self.name,
                actions=EventActions(escalate=True),  # tells LoopAgent to stop
            )


critique_gate = CritiqueGate(name="critique_gate")

agentic_rag_workflow = LoopAgent(
    name="agentic_rag_workflow",
    max_iterations=3,  # replaces the module-global workflow_state counter entirely
    sub_agents=[planner_agent, executor_agent, synthesizer_agent, critique_gate],
)