
from pydantic import BaseModel, Field


class IndexDocumentRequest(BaseModel):
    pdf_text: str = Field(min_length=1)


class AskQuestionRequest(BaseModel):
    document_id: str = Field(min_length=1)
    question: str = Field(min_length=1)
