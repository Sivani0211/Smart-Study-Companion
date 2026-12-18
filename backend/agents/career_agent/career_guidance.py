
import json

from study.services.gemini_service import generate_gemini_response


def generate_career_recommendations(
    resume_analysis: dict,
    career_goal: str = None
):
    """
    Recommend suitable career paths based on resume analysis.
    """

    if not resume_analysis:
        raise ValueError("Resume analysis is required.")

    prompt = f"""
    You are an AI Career Guidance Agent.

    Analyze the student's resume information and recommend
    suitable career opportunities.

    RESUME ANALYSIS:
    {json.dumps(resume_analysis, indent=2)}

    STUDENT'S CAREER GOAL:
    {career_goal or "Not specified"}

    Provide:

    1. Suitable entry-level job roles.
    2. Explanation of why each role matches the student's
       demonstrated skills and experience.
    3. Required skills for each role.
    4. Suggested industries.
    5. Recommended next career steps.

    RULES:

    - Base recommendations on the supplied resume.
    - Do not invent experience or qualifications.
    - Distinguish existing skills from suggested skills.
    - Prefer realistic entry-level opportunities when
      professional experience is limited.
    - If the career goal is missing, suggest several
      suitable options.
    - Do not guarantee employment or job placement.
    - Return valid JSON only.

    Use this structure:

    {{
        "career_goal": "",
        "recommended_roles": [
            {{
                "job_role": "",
                "reason": "",
                "matching_skills": [],
                "required_skills": [],
                "suggested_industries": []
            }}
        ],
        "career_steps": []
    }}
    """

    try:
        result = generate_gemini_response(prompt)

        if result.startswith("```"):
            result = result.replace("```json", "", 1)
            result = result.replace("```", "")
            result = result.strip()

        recommendations = json.loads(result)

        if not isinstance(recommendations, dict):
            raise ValueError(
                "Invalid career recommendation format."
            )

        return recommendations

    except json.JSONDecodeError as e:
        raise ValueError(
            "Gemini returned invalid career recommendation JSON."
        ) from e

    except Exception:
        raise
