
import json

from study.services.gemini_service import generate_gemini_response


def analyze_skill_gaps(
    resume_analysis: dict,
    target_role: str
):
    """
    Identify missing skills for a student's target job role.
    """

    if not resume_analysis:
        raise ValueError("Resume analysis is required.")

    if not target_role or not target_role.strip():
        raise ValueError("Target job role is required.")

    prompt = f"""
    You are an AI Skill Gap Analysis Agent.

    Compare the student's existing skills with the skills
    generally required for the target job role.

    RESUME ANALYSIS:
    {json.dumps(resume_analysis, indent=2)}

    TARGET JOB ROLE:
    {target_role}

    Analyze:

    1. Skills the student already possesses.
    2. Important skills missing for the target role.
    3. Skills that need improvement.
    4. Technical tools and technologies to learn.
    5. Priority level for each missing skill.
    6. Recommended learning resources or topics.

    RULES:

    - Use the resume as the source for existing skills.
    - Do not assume a skill is present without evidence.
    - Distinguish missing skills from skills not mentioned.
    - Recommendations should be realistic for a student.
    - Do not guarantee job placement.
    - Return valid JSON only.

    Use this structure:

    {{
        "target_role": "",
        "existing_skills": [],
        "missing_skills": [],
        "skills_to_improve": [],
        "recommended_technologies": [],
        "priority_actions": [
            {{
                "skill": "",
                "priority": "High",
                "reason": ""
            }}
        ],
        "learning_topics": []
    }}
    """

    try:
        result = generate_gemini_response(prompt)

        if result.startswith("```"):
            result = result.replace("```json", "", 1)
            result = result.replace("```", "")
            result = result.strip()

        gap_analysis = json.loads(result)

        if not isinstance(gap_analysis, dict):
            raise ValueError("Invalid skill gap analysis format.")

        return gap_analysis

    except json.JSONDecodeError as e:
        raise ValueError(
            "Gemini returned invalid skill gap analysis JSON."
        ) from e

    except Exception:
        raise
