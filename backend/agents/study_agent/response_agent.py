
def generate_final_response(
    user_query: str,
    intent: str,
    tool_result
):

    if tool_result is None:

        return "Sorry, I could not process your request."

    if isinstance(tool_result, str):

        result_text = tool_result

    else:

        result_text = str(tool_result)

    # =====================================
    # 1. GENERATE STUDY NOTES
    # =====================================

    if intent == "generate_notes":

        return (
            "Here are your AI-generated study notes:\n\n"
            + result_text
        )

    # =====================================
    # 2. GENERATE MCQ QUIZ
    # =====================================

    elif intent == "generate_quiz":

        return (
            "Your MCQ quiz has been generated successfully:\n\n"
            + result_text
        )

    # =====================================
    # 3. ANSWER PDF QUESTIONS
    # =====================================

    elif intent == "ask_question":

        return (
            "Here is the answer to your question:\n\n"
            + result_text
        )

    # =====================================
    # 4. GENERATE STUDY TIMETABLE
    # =====================================

    elif intent == "generate_timetable":

        return (
            "Your study timetable is ready:\n\n"
            + result_text
        )

    # =====================================
    # 5. RECORD STUDY PROGRESS
    # =====================================

    elif intent == "record_progress":

        return (
            "Your study progress has been recorded successfully:\n\n"
            + result_text
        )

    # =====================================
    # 6. SHOW STUDY PROGRESS
    # =====================================

    elif intent == "show_progress":

        return (
            "Here is your recorded study progress:\n\n"
            + result_text
        )

    # =====================================
    # 7. SHOW STUDY ANALYTICS
    # =====================================

    elif intent == "show_analytics":

        return (
            "Here is your study analytics:\n\n"
            + result_text
        )

    # =====================================
    # 8. GENERAL QUERY
    # =====================================

    else:

        return result_text
