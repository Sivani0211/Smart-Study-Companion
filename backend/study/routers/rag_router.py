
import uuid

from fastapi import APIRouter, Depends, HTTPException

from auth import get_current_user
from models.user import User

from study.schemas.rag import (
    IndexDocumentRequest,
    AskQuestionRequest
)

from study.services.rag_service import (
    index_document,
    retrieve_relevant_chunks
)

from study.services.gemini_service import client


router = APIRouter()


@router.post("/index-document")
def index_pdf_document(
    request: IndexDocumentRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        document_id = str(uuid.uuid4())

        result = index_document(
            pdf_text=request.pdf_text,
            student_id=current_user.id,
            document_id=document_id
        )

        return {
            "status": "success",
            "message": "PDF indexed successfully for RAG",
            **result
        }

    except ValueError as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.post("/ask-question")
def ask_pdf_question(
    request: AskQuestionRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        relevant_chunks = retrieve_relevant_chunks(
            question=request.question,
            student_id=current_user.id,
            document_id=request.document_id
        )

        if not relevant_chunks:
            raise HTTPException(
                status_code=404,
                detail="No relevant content found for this document"
            )

        context = "\n\n".join(relevant_chunks)

        prompt = f"""
        You are an academic study assistant.

        Answer the student's question using ONLY
        the information in the provided PDF context.

        If the answer is not available in the context,
        clearly say that the uploaded document does not
        contain enough information to answer.

        Keep the answer clear and student-friendly.

        PDF CONTEXT:
        {context}

        STUDENT QUESTION:
        {request.question}
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return {
            "status": "success",
            "message": "Answer generated successfully",
            "student_id": current_user.id,
            "document_id": request.document_id,
            "question": request.question,
            "answer": response.text,
            "source_chunks": relevant_chunks
        }

    except ValueError as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Question answering failed: {str(e)}"
        )
