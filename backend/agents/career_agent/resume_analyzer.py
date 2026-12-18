
import json

from study.services.gemini_service import generate_gemini_response


def analyze_resume(resume_text: str):
    """
    Analyze the student's resume using Gemini AI.
    """

    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text is required.")

    prompt = f"""
    You are an expert AI Resume Analysis Agent.

    Analyze the following student's resume.

    RESUME:
    {resume_text}

    Identify the following:

    1. Professional summary
    2. Educational qualifications
    3. Technical skills
    4. Soft skills
    5. Projects
    6. Internships and work experience
    7. Certifications
    8. Strengths
    9. Weaknesses
    10. Resume improvement suggestions

    RULES:

    - Use only information present in the resume.
    - Do not invent qualifications or experience.
    - If information is missing, mention "Not provided".
    - Give practical and constructive suggestions.
    - Return valid JSON only.

    Use this JSON structure:

    {{
        "professional_summary": "",
        "education": [],
        "technical_skills": [],
        "soft_skills": [],
        "projects": [],
        "experience": [],
        "certifications": [],
        "strengths": [],
        "weaknesses": [],
        "improvement_suggestions": []
    }}
    """

    try:
        result = generate_gemini_response(prompt)

        # Remove Markdown code fences if Gemini returns them
        if result.startswith("```"):
            result = result.replace("```json", "", 1)
            result = result.replace("```", "")
            result = result.strip()

        analysis = json.loads(result)

        if not isinstance(analysis, dict):
            raise ValueError("Invalid resume analysis format.")

        return analysis

    except json.JSONDecodeError as e:
        raise ValueError(
            "Gemini returned an invalid JSON response. Please try again."
        ) from e

    except Exception:
        raise
