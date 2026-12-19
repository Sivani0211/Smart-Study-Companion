
from langgraph.graph import StateGraph, START, END

from agents.education_agent.state import EducationAgentState

from agents.education_agent.education_pathway import (
    generate_education_pathways
)

from agents.education_agent.course_recommender import (
    recommend_courses
)

from agents.education_agent.eligibility_agent import (
    analyze_eligibility
)

from agents.education_agent.college_recommender import (
    recommend_colleges
)

from agents.education_agent.response_agent import (
    generate_education_response
)

def pathway_node(state: EducationAgentState):
    result = generate_education_pathways(
        education_level=state["education_level"],
        stream=state.get("stream"),
        academic_score=state.get("academic_score"),
        preferred_course=state.get("preferred_course")
    )

    return {
        "pathway_recommendations": result
    }

def course_node(state: EducationAgentState):
    result = recommend_courses(
        education_level=state["education_level"],
        stream=state.get("stream"),
        preferred_course=state.get("preferred_course")
    )

    return {
        "course_recommendations": result
    }

def eligibility_node(state: EducationAgentState):
    target_course = state.get("preferred_course")

    if not target_course:
        courses = state["course_recommendations"].get(
            "recommended_courses", []
        )

        if not courses:
            raise ValueError(
                "No suitable course was recommended for eligibility analysis."
            )

        target_course = courses[0]["course_name"]

    result = analyze_eligibility(
        education_level=state["education_level"],
        stream=state.get("stream"),
        academic_score=state.get("academic_score"),
        target_course=target_course
    )

    return {
        "eligibility_guidance": result
    }

def college_node(state: EducationAgentState):
    target_course = state.get("preferred_course")

    if not target_course:
        courses = state["course_recommendations"].get(
            "recommended_courses", []
        )

        if courses:
            target_course = courses[0]["course_name"]

    result = recommend_colleges(
        target_course=target_course,
        preferred_location=state.get("preferred_location"),
        budget=state.get("budget"),
        verified_colleges=state.get("verified_colleges", [])
    )

    return {
        "college_recommendations": result
    }

def response_node(state: EducationAgentState):
    result = generate_education_response(
        pathway_recommendations=state.get(
            "pathway_recommendations"
        ),
        course_recommendations=state.get(
            "course_recommendations"
        ),
        eligibility_guidance=state.get(
            "eligibility_guidance"
        ),
        college_recommendations=state.get(
            "college_recommendations"
        )
    )

    return {
        "final_response": result
    }

def build_education_agent():
    graph = StateGraph(EducationAgentState)

    graph.add_node(
        "education_pathway",
        pathway_node
    )

    graph.add_node(
        "course_recommendation",
        course_node
    )

    graph.add_node(
        "eligibility_guidance",
        eligibility_node
    )

    graph.add_node(
        "college_recommendation",
        college_node
    )

    graph.add_node(
        "response_generation",
        response_node
    )

    graph.add_edge(
        START,
        "education_pathway"
    )

    graph.add_edge(
        "education_pathway",
        "course_recommendation"
    )

    graph.add_edge(
        "course_recommendation",
        "eligibility_guidance"
    )

    graph.add_edge(
        "eligibility_guidance",
        "college_recommendation"
    )

    graph.add_edge(
        "college_recommendation",
        "response_generation"
    )

    graph.add_edge(
        "response_generation",
        END
    )

    return graph.compile()

def run_education_agent(
    student_id: int,
    education_level: str,
    stream: str = None,
    academic_score: str = None,
    preferred_course: str = None,
    preferred_location: str = None,
    budget: str = None,
    verified_colleges: list = None
):
    education_agent = build_education_agent()

    initial_state = {
        "student_id": student_id,
        "education_level": education_level,
        "stream": stream,
        "academic_score": academic_score,
        "preferred_course": preferred_course,
        "preferred_location": preferred_location,
        "budget": budget,
        "verified_colleges": verified_colleges or [],
        "pathway_recommendations": None,
        "course_recommendations": None,
        "eligibility_guidance": None,
        "college_recommendations": None,
        "final_response": None
    }

    result = education_agent.invoke(initial_state)

    return result