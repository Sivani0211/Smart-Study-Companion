
from study.services.gemini_service import client


def recognize_intent(user_query: str):

    prompt = f"""
    You are an intent recognition agent for a Smart Study Companion.

    Identify exactly what the student wants.

    Choose ONLY ONE intent from this list:

    generate_notes
    generate_quiz
    ask_question
    generate_timetable
    record_progress
    show_progress
    show_analytics
    general_query

    IMPORTANT RULES:

    1. If the student asks to create notes or summaries,
       choose generate_notes.

    2. If the student asks for MCQs or a quiz,
       choose generate_quiz.

    3. If the student asks a question about an uploaded PDF,
       choose ask_question.

    4. If the student asks to explain, describe, define,
       or find information in their PDF, choose ask_question.

    5. If the student wants to record, save, log, or update
       their study time or topic completion, choose record_progress.

    6. If the student says they studied a subject or topic
       for a particular duration and wants to log that session,
       choose record_progress.

    7. If the student asks to view, check, or retrieve their
       previously recorded study history, choose show_progress.

    8. If the student asks for total study time, subject-wise
       performance, completed topics, or study statistics,
       choose show_analytics.

    9. If the student asks to create a study timetable
       or examination schedule, choose generate_timetable.

    10. Do not confuse asking questions with generating notes.

    11. Do not confuse recording progress with viewing progress.

    Student request:
    {user_query}

    Return ONLY the intent name.
    """

    try:

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        intent = response.text.strip().lower()

        allowed_intents = {
            "generate_notes",
            "generate_quiz",
            "ask_question",
            "generate_timetable",
            "record_progress",
            "show_progress",
            "show_analytics",
            "general_query"
        }

        if intent not in allowed_intents:
            return "general_query"

        return intent

    except Exception as e:

        raise ValueError(
            f"Intent recognition failed: {str(e)}"
        )
