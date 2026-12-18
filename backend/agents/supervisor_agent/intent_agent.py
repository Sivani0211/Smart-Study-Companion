
from study.services.gemini_service import generate_gemini_response


def identify_student_intent(user_query: str):
    """
    Identify the student's intent and select
    the appropriate specialized agent.
    """

    if not user_query or not user_query.strip():
        raise ValueError("Student query is required.")

    prompt = f"""
    You are the Intent Detection Agent of Smart Study Companion.

    Analyze the student's request and select exactly one agent.

    Available agents:

    1. study_agent:
       For study notes, quizzes, academic questions,
       timetables, study progress and analytics.

    2. career_agent:
       For resume analysis, career recommendations,
       skill gap analysis and learning roadmaps.

    3. education_agent:
       For education pathways, course recommendations,
       eligibility and college enquiries.

    STUDENT REQUEST:
    {user_query}

    Return valid JSON only in this format:

    {{
        "detected_intent": "",
        "selected_agent": "",
        "reason": ""
    }}

    RULES:
    - selected_agent must be exactly one of:
      study_agent, career_agent, education_agent.
    - Choose the agent that best matches the request.
    - Do not invent a fourth agent.
    """

    result = generate_gemini_response(prompt)

    import json

    if result.startswith("```"):
        result = result.replace("```json", "", 1)
        result = result.replace("```", "").strip()

    try:
        intent = json.loads(result)
    except json.JSONDecodeError as e:
        raise ValueError("Invalid intent detection response.") from e

    if not isinstance(intent, dict):
        raise ValueError("Invalid intent detection format.")

    if intent.get("selected_agent") not in [
        "study_agent",
        "career_agent",
        "education_agent"
    ]:
        raise ValueError("Invalid specialized agent selection.")

    return intent
