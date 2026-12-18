
import json


def generate_education_response(
    pathway_recommendations: dict,
    course_recommendations: dict,
    eligibility_guidance: dict,
    college_recommendations: dict
):
    """
    Combine all Education Agent results into one final response.
    """

    if not pathway_recommendations:
        raise ValueError("Education pathway recommendations are missing.")

    if not course_recommendations:
        raise ValueError("Course recommendations are missing.")

    if not eligibility_guidance:
        raise ValueError("Eligibility guidance is missing.")

    if not college_recommendations:
        raise ValueError("College recommendations are missing.")

    response = {
        "pathway_recommendations": pathway_recommendations,
        "course_recommendations": course_recommendations,
        "eligibility_guidance": eligibility_guidance,
        "college_recommendations": college_recommendations
    }

    return json.dumps(
        response,
        ensure_ascii=False,
        indent=2
    )
