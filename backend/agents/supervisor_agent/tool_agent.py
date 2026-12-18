
from agents.study_agent.workflow import run_study_agent
from agents.career_agent.workflow import run_career_agent
from agents.education_agent.workflow import run_education_agent


def execute_selected_agent(
    state: dict,
    db=None
):
    """
    Execute the specialized agent selected by the Supervisor.
    Return JSON-safe results to the Supervisor.
    """

    student_id = state["student_id"]
    selected_agent = state["selected_agent"]
    agent_input = state.get("agent_input") or {}

    # ==========================================
    # STUDY AGENT
    # ==========================================

    if selected_agent == "study_agent":

        result = run_study_agent(
            student_id=student_id,
            user_query=agent_input.get(
                "user_query",
                state["user_query"]
            ),
            tool_input=agent_input.get("tool_input", {}),
            db=db
        )

        return {
            "final_response": result.get("final_response"),
            "tool_result": result.get("tool_result"),
            "evaluation": result.get("evaluation"),
            "detected_intent": result.get("intent")
        }

    # ==========================================
    # CAREER AGENT
    # ==========================================

    elif selected_agent == "career_agent":

        resume_text = agent_input.get("resume_text")

        if not resume_text:
            raise ValueError(
                "Resume text is required for Career Agent."
            )

        result = run_career_agent(
            student_id=student_id,
            resume_text=resume_text,
            career_goal=agent_input.get("career_goal"),
            target_role=agent_input.get("target_role")
        )

        return {
            "resume_analysis": result.get("resume_analysis"),
            "career_recommendations": result.get(
                "career_recommendations"
            ),
            "skill_gap_analysis": result.get(
                "skill_gap_analysis"
            ),
            "learning_roadmap": result.get(
                "learning_roadmap"
            ),
            "final_response": result.get("final_response")
        }

    # ==========================================
    # EDUCATION AGENT
    # ==========================================

    elif selected_agent == "education_agent":

        education_level = agent_input.get("education_level")

        if not education_level:
            raise ValueError(
                "Education level is required for Education Agent."
            )

        result = run_education_agent(
            student_id=student_id,
            education_level=education_level,
            stream=agent_input.get("stream"),
            academic_score=agent_input.get("academic_score"),
            preferred_course=agent_input.get("preferred_course"),
            preferred_location=agent_input.get(
                "preferred_location"
            ),
            budget=agent_input.get("budget"),
            verified_colleges=agent_input.get(
                "verified_colleges", []
            )
        )

        return {
            "pathway_recommendations": result.get(
                "pathway_recommendations"
            ),
            "course_recommendations": result.get(
                "course_recommendations"
            ),
            "eligibility_guidance": result.get(
                "eligibility_guidance"
            ),
            "college_recommendations": result.get(
                "college_recommendations"
            ),
            "final_response": result.get("final_response")
        }

    # ==========================================
    # INVALID AGENT
    # ==========================================

    else:

        raise ValueError(
            f"Unknown specialized agent: {selected_agent}"
        )
