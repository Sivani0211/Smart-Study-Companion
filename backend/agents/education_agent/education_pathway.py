
import json

from study.services.gemini_service import generate_gemini_response


def generate_education_pathways(
    education_level: str,
    stream: str = None,
    academic_score: str = None
):
    """
    Recommend suitable education pathways based on
    the student's current education level.
    """

    if not education_level or not education_level.strip():
        raise ValueError("Education level is required.")

    prompt = f"""
    You are an AI Education Pathway Guidance Agent.

    Help the student understand the academic pathways
    available after their current education level.

    STUDENT INFORMATION:

    Education completed: {education_level}
    Stream: {stream or "Not specified"}
    Academic score: {academic_score or "Not specified"}

    EDUCATION LEVELS:

    1. After 10th:
       Explain Intermediate, Polytechnic Diploma,
       ITI and other suitable pathways.

    2. After Intermediate:
       Explain suitable undergraduate courses and
       professional education pathways.

    3. After Diploma:
       Explain higher education options, including
       possible lateral-entry degree pathways.

    4. After Degree:
       Explain postgraduate education, professional
       certifications and higher-study options.

    RULES:

    - Recommend pathways relevant to the student's level.
    - Consider the student's stream where provided.
    - Explain the purpose of each pathway.
    - Do not invent admission eligibility requirements.
    - Mention that eligibility varies by institution,
      university, state and admission examination.
    - If information is insufficient, ask the student
      to verify the relevant requirements.
    - Return valid JSON only.

    Use this structure:

    {{
        "education_level": "",
        "available_pathways": [
            {{
                "pathway": "",
                "description": "",
                "suitable_courses": [],
                "future_opportunities": [],
                "eligibility_notes": ""
            }}
        ],
        "recommended_next_steps": [],
        "additional_information_needed": []
    }}
    """

    try:
        result = generate_gemini_response(prompt)

        if result.startswith("```"):
            result = result.replace("```json", "", 1)
            result = result.replace("```", "")
            result = result.strip()

        pathways = json.loads(result)

        if not isinstance(pathways, dict):
            raise ValueError(
                "Invalid education pathway response format."
            )

        return pathways

    except json.JSONDecodeError as e:
        raise ValueError(
            "Gemini returned invalid education pathway JSON."
        ) from e

    except Exception:
        raise
