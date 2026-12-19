
import json
import re


# ==================================================
# EDUCATION LEVEL DEFINITIONS
# ==================================================

EDUCATION_LEVELS = {
    1: {
        "name": "10th",
        "keywords": [
            "10th",
            "class 10",
            "class x",
            "ssc",
            "secondary",
            "tenth",
        ],
    },
    2: {
        "name": "Intermediate",
        "keywords": [
            "intermediate",
            "12th",
            "class 12",
            "class xii",
            "hsc",
            "higher secondary",
            "plus two",
            "puc",
            "10+2",
        ],
    },
    3: {
        "name": "Diploma",
        "keywords": [
            "diploma",
            "polytechnic",
        ],
    },
    4: {
        "name": "Degree",
        "keywords": [
            "degree",
            "b.tech",
            "btech",
            "b.e",
            "bachelor",
            "b.sc",
            "bsc",
            "b.com",
            "bcom",
            "b.a",
            "bca",
            "bba",
        ],
    },
    5: {
        "name": "Postgraduate",
        "keywords": [
            "postgraduate",
            "post graduate",
            "masters",
            "master's",
            "m.tech",
            "mtech",
            "m.e",
            "mba",
            "m.sc",
            "msc",
            "mca",
            "m.a",
        ],
    },
    6: {
        "name": "PhD",
        "keywords": [
            "phd",
            "ph.d",
            "doctorate",
            "doctoral",
        ],
    },
}


# ==================================================
# TEXT NORMALIZATION
# ==================================================

def normalize_text(value):
    if not isinstance(value, str):
        return ""

    return re.sub(r"\s+", " ", value.strip().lower())


# ==================================================
# IDENTIFY EDUCATION STAGE
# ==================================================

def identify_education_stage(value):
    """
    Identify the academic stage from user input.

    Returns:
        (stage_number, canonical_stage_name)

    Returns:
        (None, None) if the education stage is unknown.
    """

    normalized = normalize_text(value)

    if not normalized:
        return None, None

    for stage, details in EDUCATION_LEVELS.items():

        for keyword in details["keywords"]:

            normalized_keyword = normalize_text(keyword)

            pattern = (
                r"(?<![a-z0-9])"
                + re.escape(normalized_keyword)
                + r"(?![a-z0-9])"
            )

            if re.search(pattern, normalized):
                return stage, details["name"]

    return None, None


# ==================================================
# VALIDATE EDUCATION PROGRESSION
# ==================================================

def validate_preferred_course(
    education_level,
    preferred_course,
):
    """
    Prevent students from selecting an earlier
    education stage as their preferred next stage.

    Returns:
        None for valid or unclassified preferences.
        Error message for backward progression.
    """

    if not preferred_course:
        return None

    if not isinstance(preferred_course, str):
        return None

    if not preferred_course.strip():
        return None

    current_stage, current_name = identify_education_stage(
        education_level
    )

    preferred_stage, preferred_name = identify_education_stage(
        preferred_course
    )

    if current_stage is None:
        raise ValueError(
            f"Unable to identify your current education level: "
            f"{education_level}. Please provide a recognized "
            f"education level."
        )

    if (
        preferred_stage is not None
        and preferred_stage < current_stage
    ):
        return (
            f"Invalid education progression: your current "
            f"education level is {current_name}, but your "
            f"preferred course indicates {preferred_name}. "
            f"Please choose a course at your current level "
            f"or a higher academic level."
        )

    return None


# ==================================================
# GENERATE EDUCATION PATHWAYS
# ==================================================

def generate_education_pathways(
    education_level,
    stream=None,
    academic_score=None,
    preferred_course=None,
):
    """
    Generate personalized education pathways.

    Backward education progression is rejected before
    the Gemini service is imported or called.
    """

    if (
        not education_level
        or not str(education_level).strip()
    ):
        raise ValueError(
            "Please provide your current education level."
        )

    current_stage, canonical_level = identify_education_stage(
        education_level
    )

    if current_stage is None:
        raise ValueError(
            f"Unsupported education level: {education_level}. "
            f"Please enter 10th, Intermediate, Diploma, "
            f"Degree, Postgraduate or PhD."
        )

    # Validate progression before using Gemini.
    progression_error = validate_preferred_course(
        education_level,
        preferred_course,
    )

    if progression_error:
        raise ValueError(progression_error)

    # --------------------------------------------------
    # GEMINI PROMPT
    # --------------------------------------------------

    prompt = f"""
You are an expert academic education pathway advisor.

Recommend realistic and relevant future education
pathways based on the student's current academic level.

STUDENT INFORMATION:

Current Education Level: {canonical_level}
Original Education Level: {education_level}
Stream: {stream or "Not specified"}
Academic Score: {academic_score or "Not specified"}
Preferred Course: {preferred_course or "Not specified"}

IMPORTANT EDUCATION PROGRESSION RULES:

1. Recommendations must start from the student's
   current education level.

2. Never recommend an academic level that the student
   has already completed.

3. Never recommend 10th or Intermediate to a student
   whose current education level is Degree or higher.

4. For students currently in 10th, recommend suitable
   next options such as Intermediate or Diploma.

5. For students currently in Intermediate, recommend
   appropriate options such as B.Tech, B.Sc, B.Com,
   B.A, BCA, BBA or Diploma, depending on their stream.

6. For students currently in Diploma, recommend
   suitable degree programs and lateral-entry options.

7. For students currently in Degree, recommend
   postgraduate programs, professional certifications,
   specialization options or employment.

8. For students currently in Postgraduate studies,
   recommend doctoral studies, research, specialization
   or employment opportunities.

9. For PhD students, recommend postdoctoral research,
   academic careers, research positions or industry roles.

10. Respect the preferred course when academically
    appropriate.

11. Do not invent eligibility requirements, entrance
    examination rules or admission facts.

12. Explain when eligibility depends on the institution
    or examination.

13. Recommendations must be relevant to the student's
    stream and academic background.

14. Do not recommend backward academic progression.

Return ONLY valid JSON. Do not include Markdown fences.

Use this exact JSON structure:

{{
    "education_level": "{canonical_level}",
    "recommended_pathways": [
        {{
            "pathway_name": "Name of pathway",
            "description": "Explanation of pathway",
            "eligibility": "General eligibility",
            "duration": "Typical duration",
            "next_steps": [
                "First action",
                "Second action"
            ]
        }}
    ],
    "recommended_courses": [
        {{
            "course_name": "Course name",
            "description": "Course description",
            "career_opportunities": [
                "Career option 1",
                "Career option 2"
            ]
        }}
    ],
    "entrance_examinations": [
        {{
            "exam_name": "Examination name",
            "purpose": "Purpose of examination"
        }}
    ],
    "additional_information_needed": [
        "Information needed for better recommendations"
    ]
}}

Provide practical and relevant recommendations.
Do not repeat completed education stages as future pathways.
"""

    # IMPORTANT:
    # Gemini is imported only when a valid AI request
    # reaches this point. Validation tests do not need
    # the GEMINI_API_KEY.

    from study.services.gemini_service import (
        generate_gemini_response
    )

    result = generate_gemini_response(prompt)

    if not result:
        raise ValueError(
            "The AI service did not return education "
            "pathway recommendations. Please try again."
        )

    # --------------------------------------------------
    # PARSE GEMINI RESPONSE
    # --------------------------------------------------

    if isinstance(result, str):

        cleaned_result = result.strip()

        cleaned_result = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned_result,
            flags=re.IGNORECASE,
        )

        cleaned_result = re.sub(
            r"\s*```$",
            "",
            cleaned_result,
        )

        try:
            result = json.loads(cleaned_result)

        except json.JSONDecodeError as exc:
            raise ValueError(
                "The AI service returned an invalid JSON response."
            ) from exc

    if not isinstance(result, dict):
        raise ValueError(
            "The AI service returned an unexpected response format."
        )

    # --------------------------------------------------
    # VALIDATE RESPONSE STRUCTURE
    # --------------------------------------------------

    result["education_level"] = canonical_level

    expected_lists = [
        "recommended_pathways",
        "recommended_courses",
        "entrance_examinations",
        "additional_information_needed",
    ]

    for key in expected_lists:

        if not isinstance(result.get(key), list):
            result[key] = []

    return result
