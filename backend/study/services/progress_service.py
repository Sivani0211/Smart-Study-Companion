
from sqlalchemy.orm import Session

from models.study_progress import StudyProgress

def create_study_progress(
    db: Session,
    student_id: int,
    progress_data
):
    new_progress = StudyProgress(
        student_id=student_id,
        subject_name=progress_data.subject_name,
        topic_name=progress_data.topic_name,
        study_duration=progress_data.study_duration,
        completion_status=progress_data.completion_status
    )

    db.add(new_progress)
    db.commit()
    db.refresh(new_progress)

    return new_progress

def get_student_progress(
    db: Session,
    student_id: int
):
    return (
        db.query(StudyProgress)
        .filter(
            StudyProgress.student_id == student_id
        )
        .order_by(
            StudyProgress.study_date.desc()
        )
        .all()
    )