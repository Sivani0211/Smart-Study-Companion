
import json
import re

from study.services.gemini_service import generate_gemini_response


def generate_mcq_quiz(
    pdf_text: str,
    number_of_questions: int = 5
):
    """Generate and validate an MCQ quiz from PDF study material."""

    if not pdf_text or not pdf_text.strip():
        raise ValueError("Study material cannot be empty.")

    prompt = f"""
You are an expert academic quiz generator.

Read the study material and generate exactly
{number_of_questions} multiple-choice questions.

Requirements:
1. Each question must have exactly four options.
2. Use option labels A, B, C and D.
3. Only one option must be correct.
4. Include the correct answer as A, B, C or D.
5. Include a clear explanation for each answer.
6. Questions must be based only on the provided material.
7. Include a mixture of easy, medium and difficult questions.

Return ONLY valid JSON in this format:

{{
    "questions": [
        {{
            "question": "Question text",
            "options": {{
                "A": "Option A",
                "B": "Option B",
                "C": "Option C",
                "D": "Option D"
            }},
            "correct_answer": "A",
            "explanation": "Explanation of the correct answer"
        }}
    ]
}}

STUDY MATERIAL:
{pdf_text}
"""

    try:
        # Use the shared Gemini service, including its retry logic.
        response_text = generate_gemini_response(prompt)

        # Remove Markdown code fences if Gemini includes them.
        cleaned_text = response_text.strip()
        cleaned_text = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned_text,
            flags=re.IGNORECASE
        )
        cleaned_text = re.sub(r"\s*```$", "", cleaned_text)

        # Extract the JSON object.
        start = cleaned_text.find("{")
        end = cleaned_text.rfind("}")

        if start == -1 or end == -1:
            raise ValueError("Gemini did not return valid JSON.")

        result = json.loads(cleaned_text[start:end + 1])

        questions = result.get("questions")

        if not isinstance(questions, list):
            raise ValueError("Quiz response does not contain a questions list.")

        if len(questions) != number_of_questions:
            raise ValueError(
                f"Expected {number_of_questions} questions, "
                f"but received {len(questions)}."
            )

        # Validate every generated question.
        for index, question in enumerate(questions, start=1):

            if not isinstance(question, dict):
                raise ValueError(f"Question {index} has an invalid format.")

            if not isinstance(question.get("question"), str) or not question["question"].strip():
                raise ValueError(f"Question {index} is missing its question text.")

            options = question.get("options")

            if not isinstance(options, dict):
                raise ValueError(f"Question {index} has invalid options.")

            if not all(
                isinstance(options.get(letter), str) and options[letter].strip()
                for letter in ["A", "B", "C", "D"]
            ):
                raise ValueError(
                    f"Question {index} must contain four valid options: A, B, C and D."
                )

            correct_answer = question.get("correct_answer")

            if correct_answer not in ["A", "B", "C", "D"]:
                raise ValueError(
                    f"Question {index} has an invalid correct answer."
                )

            if not isinstance(question.get("explanation"), str) or not question["explanation"].strip():
                raise ValueError(
                    f"Question {index} is missing its explanation."
                )

        return {"questions": questions}

    except json.JSONDecodeError as error:
        raise ValueError(
            "Gemini returned an invalid quiz format. Please try again."
        ) from error

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(str(error)) from error
