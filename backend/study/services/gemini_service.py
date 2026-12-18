
import os
import time

from dotenv import load_dotenv
from google import genai


# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing from .env")


# Initialize Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)


# Gemini model configuration
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"

# Optional fallback model. Configure this in .env only if
# your Gemini API account supports the selected model.
FALLBACK_GEMINI_MODEL = os.getenv("GEMINI_FALLBACK_MODEL")


def is_retryable_error(error):
    """Check whether a Gemini error may be temporary."""

    error_message = str(error).upper()

    retryable_errors = [
        "429",
        "500",
        "502",
        "503",
        "504",
        "RESOURCE_EXHAUSTED",
        "UNAVAILABLE",
        "INTERNAL",
        "DEADLINE_EXCEEDED",
    ]

    return any(
        code in error_message
        for code in retryable_errors
    )


def generate_gemini_response(
    contents: str,
    model: str = DEFAULT_GEMINI_MODEL,
    max_retries: int = 1
):
    """
    Generate a response using Gemini.

    Retries temporary errors briefly and optionally
    tries a configured fallback model.
    """

    models_to_try = [model]

    if FALLBACK_GEMINI_MODEL and FALLBACK_GEMINI_MODEL != model:
        models_to_try.append(FALLBACK_GEMINI_MODEL)

    last_error = None

    for selected_model in models_to_try:

        for attempt in range(max_retries + 1):

            try:
                response = client.models.generate_content(
                    model=selected_model,
                    contents=contents
                )

                if not response.text:
                    raise RuntimeError(
                        "Gemini returned an empty response."
                    )

                return response.text.strip()

            except Exception as error:
                last_error = error

                if not is_retryable_error(error):
                    raise

                if attempt < max_retries:
                    delay = 2 ** (attempt + 1)

                    print(
                        f"Gemini model {selected_model} is temporarily "
                        f"unavailable. Retrying in {delay} seconds..."
                    )

                    time.sleep(delay)

                else:
                    print(
                        f"Gemini model {selected_model} failed "
                        f"after retries."
                    )

    raise RuntimeError(
        "Gemini is temporarily unavailable. "
        "Please try again in a few moments."
    ) from last_error


def generate_study_notes(pdf_text: str):
    """
    Generate structured study notes
    from extracted PDF text.
    """

    prompt = f"""
    You are an expert academic study assistant.

    Read the following study material and generate
    clear, detailed and student-friendly study notes.

    Follow this structure:

    1. Topic Overview
    2. Important Concepts
    3. Detailed Explanations
    4. Important Definitions
    5. Key Points for Exams
    6. Quick Revision Notes

    Use headings and bullet points.

    Do not introduce facts that are not supported
    by the provided study material.

    STUDY MATERIAL:
    {pdf_text}
    """

    return generate_gemini_response(prompt)
