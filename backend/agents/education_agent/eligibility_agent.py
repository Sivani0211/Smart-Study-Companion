
import json


def analyze_eligibility(
    education_level: str,
    stream: str = None,
    academic_score: str = None,
    target_course: str = None,
    state: str = "India"
):
    """
    Provide general admission eligibility guidance
    based on the student's academic background.
    """

    if not education_level or not education_level.strip():
        raise ValueError("Education level is required.")

    if not target_course or not target_course.strip():
        raise ValueError("Target course is required.")

    prompt = f"""
    You are an AI Education Eligibility Guidance Agent.

    Explain the general admission eligibility considerations
    for the student's selected course.

    STUDENT INFORMATION:

    Education completed: {education_level}
    Previous stream: {stream or "Not specified"}
    Academic score: {academic_score or "Not specified"}
    Target course: {target_course}
    Location: {state}

    Analyze:

    1. General educational qualifications required.
    2. Relevant subjects or streams.
    3. Minimum marks considerations, if applicable.
    4. Entrance examination requirements, if applicable.
    5. Possible admission pathways.
    6. Important documents generally required.

    RULES:

    - Do not invent exact eligibility percentages.
    - Do not claim that a student is definitely eligible
      without verified institution-specific requirements.
    - Explain that eligibility can vary by institution,
      university, category, state and admission year.
    - Distinguish general guidance from verified requirements.
    - Recommend checking official admission notifications.
    - Return valid JSON only.

    Use this structure:

    {{
        "target_course": "",
        "general_eligibility": [],
        "subject_requirements": [],
        "entrance_examinations": [],
        "admission_pathways": [],
        "documents_required": [],
        "verification_required": [],
        "eligibility_summary": ""
    }}
    """

    try:
        # Lazy import: Gemini loads only when this function runs.
        from study.services.gemini_service import (
            generate_gemini_response
        )

        result = generate_gemini_response(prompt)

        if result.startswith("```"):
            result = result.replace("```json", "", 1)
            result = result.replace("```", "")
            result = result.strip()

        eligibility = json.loads(result)

        if not isinstance(eligibility, dict):
            raise ValueError(
                "Invalid eligibility guidance format."
            )

        return eligibility

    except json.JSONDecodeError as e:
        raise ValueError(
            "Gemini returned invalid eligibility JSON."
        ) from e

    except Exception:
        raise
