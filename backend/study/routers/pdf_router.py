import os
import uuid

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException

from auth import get_current_user
from models.user import User

from study.services.pdf_service import extract_text_from_pdf
from study.services.rag_service import index_document


router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded PDF is empty"
        )

    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="PDF size must not exceed 10 MB"
        )

    filename = f"{uuid.uuid4()}.pdf"
    file_path = os.path.join(UPLOAD_DIR, filename)

    with open(file_path, "wb") as pdf_file:
        pdf_file.write(content)

    try:
        # Step 1: Extract text from the uploaded PDF
        extracted_text = extract_text_from_pdf(file_path)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in this PDF"
            )

        # Step 2: Generate a unique document ID
        document_id = str(uuid.uuid4())

        # Step 3: Automatically index the PDF in ChromaDB
        indexing_result = index_document(
            pdf_text=extracted_text,
            student_id=current_user.id,
            document_id=document_id
        )

        # Step 4: Return upload and indexing details
        return {
            "status": "success",
            "message": "PDF uploaded, text extracted and indexed successfully",
            "student_id": current_user.id,
            "document_id": document_id,
            "original_filename": file.filename,
            "total_chunks": indexing_result["total_chunks"],
            "extracted_text": extracted_text
        }

    except HTTPException:
        raise

    except ValueError as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"PDF processing failed: {str(e)}"
        )