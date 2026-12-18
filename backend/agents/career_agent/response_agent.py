
import json


def generate_career_response(
    resume_analysis: dict,
    career_recommendations: dict,
    skill_gap_analysis: dict,
    learning_roadmap: dict
):
    """
    Combine all Career Agent results into one final response.
    """

    if not resume_analysis:
        raise ValueError("Resume analysis is missing.")

    if not career_recommendations:
        raise ValueError("Career recommendations are missing.")

    if not skill_gap_analysis:
        raise ValueError("Skill gap analysis is missing.")

    if not learning_roadmap:
        raise ValueError("Learning roadmap is missing.")

    response = {
        "resume_analysis": resume_analysis,
        "career_recommendations": career_recommendations,
        "skill_gap_analysis": skill_gap_analysis,
        "learning_roadmap": learning_roadmap
    }

    return json.dumps(
        response,
        ensure_ascii=False,
        indent=2
    )
