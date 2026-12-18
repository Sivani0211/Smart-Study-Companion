
import json
from typing import Any

from langgraph.graph import StateGraph, START, END

from agents.study_agent.state import StudyAgentState
from agents.study_agent.intent_agent import recognize_intent
from agents.study_agent.tool_agent import execute_study_tool
from agents.study_agent.response_agent import generate_final_response
from agents.study_agent.evaluator_agent import evaluate_tool_result


# STEP 1: INTENT RECOGNITION
def intent_node(state: StudyAgentState):
    intent = recognize_intent(state["user_query"])
    return {"intent": intent}


# STEP 2: CONDITIONAL ROUTING
def route_by_intent(state: StudyAgentState):
    intent = state["intent"]

    allowed_routes = {
        "generate_notes",
        "generate_quiz",
        "ask_question",
        "generate_timetable",
        "record_progress",
        "show_progress",
        "show_analytics",
        "general_query"
    }

    if intent not in allowed_routes:
        return "general_query"

    return intent


# STEP 3: SHARED TOOL EXECUTION
def execute_tool(state: StudyAgentState, selected_intent: str):
    result = execute_study_tool(
        intent=selected_intent,
        tool_input=state.get("tool_input") or {},
        student_id=state["student_id"],
        db=state["db"]
    )

    if isinstance(result, (dict, list)):
        result = json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        )
    else:
        result = str(result)

    return {"tool_result": result}


# STEP 4: SPECIALIZED TOOL NODES
def notes_node(state: StudyAgentState):
    return execute_tool(state, "generate_notes")


def quiz_node(state: StudyAgentState):
    return execute_tool(state, "generate_quiz")


def question_node(state: StudyAgentState):
    return execute_tool(state, "ask_question")


def timetable_node(state: StudyAgentState):
    return execute_tool(state, "generate_timetable")


def record_progress_node(state: StudyAgentState):
    return execute_tool(state, "record_progress")


def show_progress_node(state: StudyAgentState):
    return execute_tool(state, "show_progress")


def analytics_node(state: StudyAgentState):
    return execute_tool(state, "show_analytics")


def general_node(state: StudyAgentState):
    return execute_tool(state, "general_query")


# STEP 5: EVALUATION AGENT
def evaluation_node(state: StudyAgentState):
    evaluation = evaluate_tool_result(
        user_query=state["user_query"],
        intent=state["intent"],
        tool_result=state["tool_result"]
    )

    return {"evaluation": evaluation}


# STEP 6: EVALUATION ROUTING
def route_after_evaluation(state: StudyAgentState):

    if state["evaluation"] == "PASS":
        return "response"

    # Never retry database-writing operations
    if state["intent"] == "record_progress":
        return "response"

    # Allow only one retry for other operations
    if state.get("retry_count", 0) < 1:
        return "retry"

    return "response"


# STEP 7: RETRY NODE
def retry_node(state: StudyAgentState):
    return {
        "retry_count": state.get("retry_count", 0) + 1
    }


def route_retry(state: StudyAgentState):
    return route_by_intent(state)


# STEP 8: RESPONSE GENERATION
def response_node(state: StudyAgentState):
    final_response = generate_final_response(
        user_query=state["user_query"],
        intent=state["intent"],
        tool_result=state["tool_result"]
    )

    return {"final_response": final_response}


# STEP 9: BUILD LANGGRAPH WORKFLOW
def build_study_agent():

    graph = StateGraph(StudyAgentState)

    graph.add_node("intent_recognition", intent_node)

    graph.add_node("notes_tool", notes_node)
    graph.add_node("quiz_tool", quiz_node)
    graph.add_node("question_tool", question_node)
    graph.add_node("timetable_tool", timetable_node)
    graph.add_node("record_progress_tool", record_progress_node)
    graph.add_node("show_progress_tool", show_progress_node)
    graph.add_node("analytics_tool", analytics_node)
    graph.add_node("general_tool", general_node)

    graph.add_node("evaluation", evaluation_node)
    graph.add_node("retry", retry_node)
    graph.add_node("response_generation", response_node)

    graph.add_edge(START, "intent_recognition")

    graph.add_conditional_edges(
        "intent_recognition",
        route_by_intent,
        {
            "generate_notes": "notes_tool",
            "generate_quiz": "quiz_tool",
            "ask_question": "question_tool",
            "generate_timetable": "timetable_tool",
            "record_progress": "record_progress_tool",
            "show_progress": "show_progress_tool",
            "show_analytics": "analytics_tool",
            "general_query": "general_tool"
        }
    )

    tool_nodes = [
        "notes_tool",
        "quiz_tool",
        "question_tool",
        "timetable_tool",
        "record_progress_tool",
        "show_progress_tool",
        "analytics_tool",
        "general_tool"
    ]

    for node in tool_nodes:
        graph.add_edge(node, "evaluation")

    graph.add_conditional_edges(
        "evaluation",
        route_after_evaluation,
        {
            "response": "response_generation",
            "retry": "retry"
        }
    )

    graph.add_conditional_edges(
        "retry",
        route_retry,
        {
            "generate_notes": "notes_tool",
            "generate_quiz": "quiz_tool",
            "ask_question": "question_tool",
            "generate_timetable": "timetable_tool",
            "record_progress": "record_progress_tool",
            "show_progress": "show_progress_tool",
            "show_analytics": "analytics_tool",
            "general_query": "general_tool"
        }
    )

    graph.add_edge("response_generation", END)

    return graph.compile()


study_agent = build_study_agent()


# STEP 10: RUN STUDY AGENT
def run_study_agent(
    student_id: int,
    user_query: str,
    tool_input: dict = None,
    db: Any = None
):

    initial_state = {
        "student_id": student_id,
        "user_query": user_query,
        "intent": None,
        "tool_input": tool_input or {},
        "tool_result": None,
        "final_response": None,
        "evaluation": None,
        "retry_count": 0,
        "db": db
    }

    result = study_agent.invoke(initial_state)

    return result
