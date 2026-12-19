
import json


def recommend_colleges(
    target_course: str,
    preferred_location: str = None,
    budget: str = None,
    verified_colleges: list = None
):
    """
    Recommend colleges using supplied college information.

    The agent must not invent college details.
    """

    if not target_course or not target_course.strip():
        raise ValueError("Target course is required.")

    if not verified_colleges:
        return {
            "target_course": target_course,
            "recommended_colleges": [],
            "message": (
                "Verified college information is not available yet. "
                "Please provide verified college records before "
                "making college recommendations."
            )
        }

    prompt = f"""
    You are an AI College Recommendation Agent.

    Recommend colleges using ONLY the verified college
    information supplied below.

    TARGET COURSE:
    {target_course}

    PREFERRED LOCATION:
    {preferred_location or "Not specified"}

    STUDENT BUDGET:
    {budget or "Not specified"}

    VERIFIED COLLEGE INFORMATION:
    {json.dumps(verified_colleges, indent=2)}

    TASKS:

    1. Identify colleges offering the target course.
    2. Consider the preferred location.
    3. Consider the student's budget where fee information
       is available.
    4. Explain why each college may be suitable.
    5. Include official website and admission information
       only when present in the supplied records.

    RULES:

    - Recommend only colleges present in the supplied data.
    - Never invent college names, fees, rankings or facilities.
    - Do not assume a college offers a course unless the
      supplied information confirms it.
    - Mark unavailable information as "Not provided".
    - Do not guarantee admission.
    - Return valid JSON only.

    Use this structure:

    {{
        "target_course": "",
        "recommended_colleges": [
            {{
                "college_name": "",
                "location": "",
                "available_courses": [],
                "fees": "",
                "official_website": "",
                "admission_information": "",
                "reason_for_recommendation": ""
            }}
        ],
        "message": ""
    }}
    """

    try:
        # Import Gemini only when verified records are available.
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
                "Invalid college recommendation format."
            )

        return recommendations

    except json.JSONDecodeError as e:
        raise ValueError(
            "Gemini returned invalid college recommendation JSON."
        ) from e

    except Exception:
        raise
