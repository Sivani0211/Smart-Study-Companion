
import json

from study.services.gemini_service import generate_gemini_response


def generate_learning_roadmap(
    target_role: str,
    skill_gap_analysis: dict
):
    """
    Generate a personalized learning roadmap.
    """

    if not target_role or not target_role.strip():
        raise ValueError("Target job role is required.")

    if not skill_gap_analysis:
        raise ValueError("Skill gap analysis is required.")

    prompt = f"""
    You are an AI Learning Roadmap Agent.

    Create a personalized learning roadmap for a student
    preparing for a target job role.

    TARGET JOB ROLE:
    {target_role}

    SKILL GAP ANALYSIS:
    {json.dumps(skill_gap_analysis, indent=2)}

    Create a practical roadmap containing:

    1. Learning phases in the correct order.
    2. Skills and technologies to learn.
    3. Topics to cover in each phase.
    4. Practical projects to build.
    5. Suggested learning resources or resource types.
    6. Estimated duration for each phase.
    7. Final preparation activities.

    RULES:

    - Prioritize important missing skills.
    - Start with fundamentals before advanced concepts.
    - Include practical hands-on projects.
    - Keep the roadmap realistic for a student.
    - Do not guarantee employment.
    - Return valid JSON only.

    Use this structure:

    {{
        "target_role": "",
        "total_duration": "",
        "learning_phases": [
            {{
                "phase": 1,
                "title": "",
                "duration": "",
                "skills_to_learn": [],
                "topics": [],
                "practical_projects": [],
                "resources": []
            }}
        ],
        "final_preparation": []
    }}
    """

    try:
        result = generate_gemini_response(prompt)

        if result.startswith("```"):
            result = result.replace("```json", "", 1)
            result = result.replace("```", "")
            result = result.strip()

        roadmap = json.loads(result)

        if not isinstance(roadmap, dict):
            raise ValueError("Invalid learning roadmap format.")

        return roadmap

    except json.JSONDecodeError as e:
        raise ValueError(
            "Gemini returned invalid learning roadmap JSON."
        ) from e

    except Exception:
        raise
