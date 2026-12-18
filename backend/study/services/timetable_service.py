
import time
from datetime import date


from study.services.gemini_service import client


def generate_study_timetable(
    subjects,
    exam_date,
    daily_available_hours
):
    today = date.today()
    remaining_days = (exam_date - today).days

    if remaining_days <= 0:
        raise ValueError(
            "Exam date must be in the future."
        )

    if not subjects:
        raise ValueError(
            "No study material was provided."
        )

    subject_details = []

    for subject in subjects:

        # Support both Pydantic models and dictionaries.
        if isinstance(subject, dict):
            subject_name = subject.get("subject_name", "Study Material")
            difficulty = subject.get("difficulty", "medium")
            topics = subject.get("topics", [])
        else:
            subject_name = subject.subject_name
            difficulty = subject.difficulty
            topics = subject.topics

        topic_text = "\n".join(
            f"- {topic}"
            for topic in topics
            if topic and str(topic).strip()
        )

        subject_details.append(
            f"""
            Subject: {subject_name}
            Difficulty: {difficulty}

            Provided study material:
            {topic_text}
            """
        )

    subject_information = "\n".join(subject_details)

    prompt = f"""
You are an expert AI academic study planning agent.

Create a realistic, personalized study timetable using
ONLY the study material supplied below.

STUDENT DETAILS
---------------
Today's date: {today}
Examination date: {exam_date}
Days remaining: {remaining_days}
Available study hours per day: {daily_available_hours}

STUDY MATERIAL
--------------
{subject_information}

STRICT CONTENT RULES
--------------------
1. Use only topics and concepts explicitly present in the
   supplied study material.
2. If the supplied material is a PDF's extracted text,
   identify its actual topics and organize them into a
   sensible study sequence.
3. Never introduce unrelated subjects, topics, algorithms,
   concepts, or examples that are absent from the material.
4. Do not treat the entire extracted PDF text as one topic.
5. Cover all identifiable topics from the supplied material.
6. Do not invent topics merely to fill the timetable.
7. If a topic is unclear, retain its original wording rather
   than guessing its meaning.

SCHEDULING RULES
----------------
1. Create a schedule for the days before the examination.
2. Distribute the topics across the available days.
3. Give difficult topics more study time when appropriate.
4. Divide each day into clear study sessions.
5. Include short breaks between study sessions.
6. Include revision and practice based on the supplied topics.
7. Do not exceed {daily_available_hours} study hours per day.
8. Make the schedule realistic and achievable.
9. Mention the actual calendar date for every day.
10. Do not schedule study sessions after the examination date.

OUTPUT FORMAT
-------------
Return a well-formatted Markdown response using this structure:

# Personalized Study Timetable

## 1. Study Overview
- Examination date
- Days remaining
- Available study hours per day
- Number of topics identified

## 2. Study Strategy
Briefly explain how the topics are distributed.

## 3. Daily Study Schedule

Create a separate Markdown table for each study day.

Each table must contain:
| Time / Session | Topic | Duration | Activity |

Include breaks as separate rows.
Clearly distinguish study time from break time.

## 4. Revision and Practice Plan
Include revision and practice only for topics in the
provided material.

## 5. Final Exam Preparation Tips
Give concise, practical tips.

FORMATTING RULES
----------------
- Use proper Markdown headings.
- Use readable Markdown tables.
- Use concise descriptions.
- Do not return JSON.
- Do not include programming code.
- Do not add topics outside the supplied material.
- Return only the completed timetable.
"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            timetable = response.text

            if not timetable or not timetable.strip():
                raise ValueError(
                    "Gemini returned an empty timetable."
                )

            return timetable.strip()

        except Exception as e:
            if attempt == 2:
                raise ValueError(
                    "Gemini is temporarily unavailable. "
                    f"Please try again later. Details: {str(e)}"
                )

            time.sleep(5 * (attempt + 1))
