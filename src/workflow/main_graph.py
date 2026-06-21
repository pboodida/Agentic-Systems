# src/workflow/main_graph.py
from google.adk import Workflow
from typing import Optional

from src.agents.planner import planner_agent
from src.agents.executor import executor_agent
from src.agents.synthesizer import synthesizer_agent
from src.agents.critique import critique_agent

# --- STATE TRACKING ---
# Replaces the iteration variable from your manual while loop
workflow_state = {
    "current_iteration": 1,
    "max_iterations": 3
}

def reset_workflow_state(max_iters: int = 3):
    """Helper to reset the counter before a new user query."""
    workflow_state["current_iteration"] = 1
    workflow_state["max_iterations"] = max_iters

# --- ROUTING LOGIC ---
def critique_router(critique_response: Optional[str] = None) -> str:
    """
    Reads the Critique Agent's output and routes the workflow.
    Enforces a max iteration limit to prevent infinite loops.
    """
    current = workflow_state["current_iteration"]
    maximum = workflow_state["max_iterations"]
    
    print(f"\n🔄 [Workflow Route] Evaluating Iteration {current} of {maximum}")

    if critique_response is None:
        print("⚠️ [Workflow Route] No critique response found. Defaulting to END.")
        return "APPROVED" # Failsafe

    response_text = str(critique_response).upper()

    # Step 1: Check for explicit approval
    if "APPROVED" in response_text:
        print("✅ [Workflow Route] Report APPROVED by Critique. Finishing execution.")
        return "APPROVED"

    # Step 2: Check for rejection and iteration limits
    if "REJECTED" in response_text:
        if current >= maximum:
            print("⚠️ [Workflow Route] Max iterations reached. Forcing loop termination.")
            # Returning "APPROVED" tricks the graph into ending the loop
            return "APPROVED" 
            
        print("❌ [Workflow Route] Report REJECTED. Looping back to Planner...")
        workflow_state["current_iteration"] += 1
        return "REJECTED"

    # Default fallback
    return "APPROVED"


# --- ADK GRAPH ---
agentic_rag_workflow = Workflow(
    name="agentic_rag_workflow",
    edges=[
        ("START", planner_agent),
        (planner_agent, executor_agent),
        (executor_agent, synthesizer_agent),
        (synthesizer_agent, critique_agent),
        (critique_agent, critique_router),
        (critique_router, {
            "REJECTED": planner_agent, # THIS creates the loop!
        }),
    ],
)