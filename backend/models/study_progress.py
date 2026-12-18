
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.sql import func

from database import Base

class StudyProgress(Base):
    __tablename__ = "study_progress"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    subject_name = Column(
        String(150),
        nullable=False
    )

    topic_name = Column(
        String(200),
        nullable=False
    )

    study_duration = Column(
        Float,
        nullable=False
    )

    completion_status = Column(
        String(50),
        default="in_progress"
    )

    study_date = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )