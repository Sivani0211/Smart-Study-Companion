
from langgraph.graph import StateGraph, START, END

from agents.supervisor_agent.state import SupervisorAgentState

from agents.supervisor_agent.intent_agent import (
    identify_student_intent
)

from agents.supervisor_agent.tool_agent import (
    execute_selected_agent
)

from agents.supervisor_agent.evaluator_agent import (
    evaluate_agent_response
)


# ==========================================
# 1. INTENT DETECTION
# ==========================================

def intent_node(state: SupervisorAgentState):

    result = identify_student_intent(
        state["user_query"]
    )

    return {
        "detected_intent": result["detected_intent"],
        "selected_agent": result["selected_agent"]
    }


# ==========================================
# 2. AGENT EXECUTION
# ==========================================

def execution_node(state: SupervisorAgentState, db=None):

    result = execute_selected_agent(
        state=state,
        db=db
    )

    return {
        "agent_response": result
    }


# ==========================================
# 3. RESPONSE EVALUATION
# ==========================================

def evaluation_node(state: SupervisorAgentState):

    evaluation = evaluate_agent_response(
        user_query=state["user_query"],
        agent_response=state["agent_response"]
    )

    return {
        "evaluation": evaluation
    }


# ==========================================
# 4. RETRY COUNTER
# ==========================================

def retry_node(state: SupervisorAgentState):

    return {
        "retry_count": state["retry_count"] + 1
    }


# ==========================================
# 5. DECIDE WHETHER TO RETRY
# ==========================================

def route_after_evaluation(state: SupervisorAgentState):

    if state["evaluation"] == "PASS":
        return "finish"

    if state["retry_count"] >= 1:
        return "finish"

    # Avoid duplicate progress records.
    if (
        state["selected_agent"] == "study_agent"
        and state.get("agent_response", {}).get(
            "detected_intent"
        ) == "record_progress"
    ):
        return "finish"

    return "retry"


# ==========================================
# 6. FINAL RESPONSE
# ==========================================

def response_node(state: SupervisorAgentState):

    response = state["agent_response"]

    if isinstance(response, dict):
        final_response = response.get("final_response")

        if not final_response:
            final_response = str(response)
    else:
        final_response = str(response)

    return {
        "final_response": final_response
    }


# ==========================================
# 7. BUILD SUPERVISOR WORKFLOW
# ==========================================

def build_supervisor_workflow(db=None):

    graph = StateGraph(SupervisorAgentState)

    graph.add_node(
        "intent_detection",
        intent_node
    )

    graph.add_node(
        "agent_execution",
        lambda state: execution_node(state, db)
    )

    graph.add_node(
        "response_evaluation",
        evaluation_node
    )

    graph.add_node(
        "retry",
        retry_node
    )

    graph.add_node(
        "final_response",
        response_node
    )

    graph.add_edge(
        START,
        "intent_detection"
    )

    graph.add_edge(
        "intent_detection",
        "agent_execution"
    )

    graph.add_edge(
        "agent_execution",
        "response_evaluation"
    )

    graph.add_conditional_edges(
        "response_evaluation",
        route_after_evaluation,
        {
            "retry": "retry",
            "finish": "final_response"
        }
    )

    graph.add_edge(
        "retry",
        "agent_execution"
    )

    graph.add_edge(
        "final_response",
        END
    )

    return graph.compile()


# ==========================================
# 8. RUN SUPERVISOR AGENT
# ==========================================

def run_supervisor_agent(
    student_id: int,
    user_query: str,
    agent_input: dict = None,
    db=None
):

    if not user_query or not user_query.strip():
        raise ValueError("Student query is required.")

    initial_state = {
        "student_id": student_id,
        "user_query": user_query,
        "detected_intent": None,
        "selected_agent": None,
        "agent_input": agent_input or {},
        "agent_response": None,
        "evaluation": None,
        "retry_count": 0,
        "final_response": None
    }

    supervisor = build_supervisor_workflow(db=db)

    result = supervisor.invoke(initial_state)

    return result
