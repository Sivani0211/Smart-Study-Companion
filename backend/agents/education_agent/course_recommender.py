
import json


def recommend_courses(
    education_level: str,
    stream: str = None,
    preferred_course: str = None
):
    """
    Recommend suitable courses based on the student's
    education background and preferences.
    """

    if not education_level or not education_level.strip():
        raise ValueError("Education level is required.")

    prompt = f"""
    You are an AI Course Recommendation Agent.

    Recommend suitable academic courses for the student.

    STUDENT INFORMATION:

    Education completed: {education_level}
    Previous stream: {stream or "Not specified"}
    Preferred course or interest: {preferred_course or "Not specified"}

    Analyze the student's background and suggest
    appropriate courses.

    Consider:

    1. Engineering and technology.
    2. Science and computer applications.
    3. Commerce and management.
    4. Arts and humanities.
    5. Healthcare and life sciences.
    6. Diploma and vocational education.
    7. Professional and interdisciplinary courses.

    RULES:

    - Recommend courses appropriate to the student's
      education level.
    - Consider the student's stream and interests.
    - Explain why each course may be suitable.
    - Mention important subjects or skills involved.
    - Mention possible career opportunities.
    - Do not invent admission eligibility requirements.
    - Clearly mention that course eligibility depends
      on the institution and applicable admission rules.
    - Return valid JSON only.

    Use this structure:

    {{
        "education_level": "",
        "recommended_courses": [
            {{
                "course_name": "",
                "course_level": "",
                "description": "",
                "why_suitable": "",
                "important_subjects": [],
                "career_opportunities": [],
                "eligibility_notes": ""
            }}
        ],
        "recommended_next_steps": []
    }}
    """

    try:
        # Import Gemini only when recommendations are requested.
        from study.services.gemini_service import (
            generate_gemini_response
        )

        result = generate_gemini_response(prompt)

        if result.startswith("```"):
            result = result.replace("```json", "", 1)
            result = result.replace("```", "")
            result = result.strip()

        recommendations = json.loads(result)

        if not isinstance(recommendations, dict):
            raise ValueError(
                "Invalid course recommendation format."
            )

        return recommendations

    except json.JSONDecodeError as e:
        raise ValueError(
            "Gemini returned invalid course recommendation JSON."
        ) from e

    except Exception:
        raise
