
from langgraph.graph import StateGraph, START, END

from agents.career_agent.state import CareerAgentState
from agents.career_agent.resume_analyzer import analyze_resume
from agents.career_agent.career_guidance import (
    generate_career_recommendations
)
from agents.career_agent.skill_gap_analyzer import (
    analyze_skill_gaps
)
from agents.career_agent.learning_roadmap import (
    generate_learning_roadmap
)
from agents.career_agent.response_agent import (
    generate_career_response
)


def resume_analysis_node(state: CareerAgentState):
    result = analyze_resume(state["resume_text"])

    return {
        "resume_analysis": result
    }


def career_guidance_node(state: CareerAgentState):
    result = generate_career_recommendations(
        resume_analysis=state["resume_analysis"],
        career_goal=state.get("career_goal")
    )

    return {
        "career_recommendations": result
    }


def skill_gap_node(state: CareerAgentState):
    target_role = state.get("target_role")

    if not target_role:
        target_role = state["career_recommendations"][
            "recommended_roles"
        ][0]["job_role"]

    result = analyze_skill_gaps(
        resume_analysis=state["resume_analysis"],
        target_role=target_role
    )

    return {
        "target_role": target_role,
        "skill_gap_analysis": result
    }


def learning_roadmap_node(state: CareerAgentState):
    result = generate_learning_roadmap(
        target_role=state["target_role"],
        skill_gap_analysis=state["skill_gap_analysis"]
    )

    return {
        "learning_roadmap": result
    }


def response_node(state: CareerAgentState):
    result = generate_career_response(
        resume_analysis=state["resume_analysis"],
        career_recommendations=state["career_recommendations"],
        skill_gap_analysis=state["skill_gap_analysis"],
        learning_roadmap=state["learning_roadmap"]
    )

    return {
        "final_response": result
    }


def build_career_agent():

    graph = StateGraph(CareerAgentState)

    graph.add_node("resume_analysis", resume_analysis_node)
    graph.add_node("career_guidance", career_guidance_node)
    graph.add_node("skill_gap_analysis", skill_gap_node)
    graph.add_node("learning_roadmap", learning_roadmap_node)
    graph.add_node("response_generation", response_node)

    graph.add_edge(START, "resume_analysis")
    graph.add_edge("resume_analysis", "career_guidance")
    graph.add_edge("career_guidance", "skill_gap_analysis")
    graph.add_edge("skill_gap_analysis", "learning_roadmap")
    graph.add_edge("learning_roadmap", "response_generation")
    graph.add_edge("response_generation", END)

    return graph.compile()


career_agent = build_career_agent()


def run_career_agent(
    student_id: int,
    resume_text: str,
    career_goal: str = None,
    target_role: str = None
):

    initial_state = {
        "student_id": student_id,
        "resume_text": resume_text,
        "career_goal": career_goal,
        "target_role": target_role,
        "extracted_skills": None,
        "resume_analysis": None,
        "career_recommendations": None,
        "skill_gap_analysis": None,
        "learning_roadmap": None,
        "final_response": None
    }

    result = career_agent.invoke(initial_state)

    return result
