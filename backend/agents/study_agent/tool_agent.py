
from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from study.services.gemini_service import (
    generate_study_notes,
    client
)

from study.services.quiz_service import generate_mcq_quiz

from study.services.rag_service import retrieve_relevant_chunks

from study.services.timetable_service import generate_study_timetable

from study.schemas.timetable import SubjectInput

from study.schemas.progress import StudyProgressRequest

from study.services.progress_service import (
    create_study_progress,
    get_student_progress
)

from study.services.analytics_service import get_study_analytics


def execute_study_tool(
    intent: str,
    tool_input: dict,
    student_id: int,
    db: Optional[Session] = None
):

    try:

        # =====================================
        # 1. GENERATE STUDY NOTES
        # =====================================

        if intent == "generate_notes":

            pdf_text = tool_input.get("pdf_text")

            if not pdf_text:
                raise ValueError(
                    "PDF text is required to generate notes."
                )

            return generate_study_notes(pdf_text)

        # =====================================
        # 2. GENERATE MCQ QUIZ
        # =====================================

        elif intent == "generate_quiz":

            pdf_text = tool_input.get("pdf_text")

            if not pdf_text:
                raise ValueError(
                    "PDF text is required to generate a quiz."
                )

            number_of_questions = tool_input.get(
                "number_of_questions", 5
            )

            return generate_mcq_quiz(
                pdf_text,
                number_of_questions
            )

        # =====================================
        # 3. ANSWER QUESTIONS USING PDF RAG
        # =====================================

        elif intent == "ask_question":

            document_id = tool_input.get("document_id")

            question = (
                tool_input.get("question")
                or tool_input.get("user_query")
            )

            if not document_id:
                raise ValueError(
                    "Document ID is required. Upload your PDF first."
                )

            if not question:
                raise ValueError(
                    "Please provide a question about your PDF."
                )

            relevant_chunks = retrieve_relevant_chunks(
                question=question,
                student_id=student_id,
                document_id=document_id
            )

            if not relevant_chunks:
                raise ValueError(
                    "No relevant content found in this document."
                )

            context = "\n\n".join(relevant_chunks)

            prompt = f"""
            You are an AI academic tutor.

            Answer the student's question using ONLY the
            information provided in the PDF context.

            PDF CONTEXT:
            {context}

            STUDENT QUESTION:
            {question}

            RULES:

            1. Give a clear and accurate answer.
            2. Explain concepts in simple language.
            3. Do not invent information.
            4. If the answer is not available in the PDF,
               clearly say that the information is not
               available in the uploaded document.
            """

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            return response.text

        # =====================================
        # 4. GENERATE STUDY TIMETABLE
        # =====================================

        elif intent == "generate_timetable":

            subjects_data = tool_input.get("subjects")

            exam_date_value = tool_input.get("exam_date")

            daily_available_hours = tool_input.get(
                "daily_available_hours"
            )

            if not subjects_data:
                raise ValueError(
                    "Please provide your subjects and topics."
                )

            if not exam_date_value:
                raise ValueError(
                    "Please provide your exam date."
                )

            if daily_available_hours is None:
                raise ValueError(
                    "Please provide your daily available study hours."
                )

            subjects = [
                SubjectInput.model_validate(subject)
                for subject in subjects_data
            ]

            if isinstance(exam_date_value, str):

                exam_date_value = date.fromisoformat(
                    exam_date_value
                )

            return generate_study_timetable(
                subjects=subjects,
                exam_date=exam_date_value,
                daily_available_hours=daily_available_hours
            )

        # =====================================
        # 5. RECORD STUDY PROGRESS
        # =====================================

        elif intent == "record_progress":

            if db is None:
                raise ValueError(
                    "Database session is not available."
                )

            progress_data = StudyProgressRequest.model_validate({
                "subject_name": tool_input.get("subject_name"),
                "topic_name": tool_input.get("topic_name"),
                "study_duration": tool_input.get("study_duration"),
                "completion_status": tool_input.get(
                    "completion_status", "in_progress"
                )
            })

            saved_progress = create_study_progress(
                db=db,
                student_id=student_id,
                progress_data=progress_data
            )

            return {
                "message": "Study progress recorded successfully.",
                "id": saved_progress.id,
                "student_id": saved_progress.student_id,
                "subject_name": saved_progress.subject_name,
                "topic_name": saved_progress.topic_name,
                "study_duration": saved_progress.study_duration,
                "completion_status": saved_progress.completion_status,
                "study_date": (
                    saved_progress.study_date.isoformat()
                    if saved_progress.study_date else None
                )
            }

        # =====================================
        # 6. SHOW STUDY PROGRESS
        # =====================================

        elif intent == "show_progress":

            if db is None:
                raise ValueError(
                    "Database session is not available."
                )

            progress_records = get_student_progress(
                db=db,
                student_id=student_id
            )

            if not progress_records:

                return {
                    "message": "No study progress records found.",
                    "records": []
                }

            records = []

            for record in progress_records:

                records.append({
                    "id": record.id,
                    "subject_name": record.subject_name,
                    "topic_name": record.topic_name,
                    "study_duration": record.study_duration,
                    "completion_status": record.completion_status,
                    "study_date": (
                        record.study_date.isoformat()
                        if record.study_date else None
                    )
                })

            return {
                "message": "Study progress retrieved successfully.",
                "total_records": len(records),
                "records": records
            }

        # =====================================
        # 7. SHOW STUDY ANALYTICS
        # =====================================

        elif intent == "show_analytics":

            if db is None:
                raise ValueError(
                    "Database session is not available."
                )

            analytics = get_study_analytics(
                db=db,
                student_id=student_id
            )

            return analytics

        # =====================================
        # 8. GENERAL QUERY
        # =====================================

        else:

            return (
                "Please provide a study-related request."
            )

    except Exception as e:

        raise ValueError(
            f"Study tool execution failed: {str(e)}"
        )
