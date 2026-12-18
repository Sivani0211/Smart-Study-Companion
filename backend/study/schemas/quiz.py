from pydantic import BaseModel, Field


class QuizRequest(BaseModel):
    pdf_text: str = Field(min_length=1)
    number_of_questions: int = Field(default=15, ge=1, le=100)