
from sqlalchemy.orm import Session
from sqlalchemy import func, case

from models.study_progress import StudyProgress


def get_study_analytics(
    db: Session,
    student_id: int
):
    # Calculate overall study statistics
    overall = (
        db.query(
            func.coalesce(
                func.sum(StudyProgress.study_duration), 0
            ),
            func.count(StudyProgress.id),
            func.coalesce(
                func.sum(
                    case(
                        (
                            StudyProgress.completion_status == "completed",
                            1
                        ),
                        else_=0
                    )
                ),
                0
            )
        )
        .filter(
            StudyProgress.student_id == student_id
        )
        .first()
    )

    total_study_minutes = float(overall[0] or 0)
    total_sessions = int(overall[1] or 0)
    completed_topics = int(overall[2] or 0)

    # Calculate subject-wise statistics
    subject_results = (
        db.query(
            StudyProgress.subject_name,
            func.coalesce(
                func.sum(StudyProgress.study_duration), 0
            ),
            func.count(StudyProgress.id),
            func.coalesce(
                func.sum(
                    case(
                        (
                            StudyProgress.completion_status == "completed",
                            1
                        ),
                        else_=0
                    )
                ),
                0
            )
        )
        .filter(
            StudyProgress.student_id == student_id
        )
        .group_by(
            StudyProgress.subject_name
        )
        .all()
    )

    subject_analytics = []

    for subject in subject_results:
        subject_analytics.append({
            "subject_name": subject[0],
            "total_study_minutes": float(subject[1] or 0),
            "total_sessions": int(subject[2] or 0),
            "completed_topics": int(subject[3] or 0)
        })

    return {
        "student_id": student_id,
        "total_study_minutes": total_study_minutes,
        "total_study_sessions": total_sessions,
        "completed_topics": completed_topics,
        "subject_wise_analytics": subject_analytics
    }
