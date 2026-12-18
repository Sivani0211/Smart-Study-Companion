
from pydantic import BaseModel


class StudyNotesRequest(BaseModel):
    pdf_text: str
