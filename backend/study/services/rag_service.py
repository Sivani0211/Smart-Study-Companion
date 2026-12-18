
import os
import uuid

import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter

from study.services.gemini_service import client


# --------------------------------------------------
# CHROMADB CONFIGURATION
# --------------------------------------------------

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

CHROMA_DIR = os.path.join(BASE_DIR, "chroma_db")

print("CHROMA DATABASE PATH:", CHROMA_DIR)

chroma_client = chromadb.PersistentClient(
    path=CHROMA_DIR
)

collection = chroma_client.get_or_create_collection(
    name="study_documents"
)


# --------------------------------------------------
# GEMINI EMBEDDING CONFIGURATION
# --------------------------------------------------

EMBEDDING_MODEL = "gemini-embedding-001"

BATCH_SIZE = 50


# --------------------------------------------------
# GENERATE EMBEDDINGS IN BATCHES
# --------------------------------------------------

def generate_embeddings(texts: list[str], task_type: str):

    if not texts:
        return []

    all_embeddings = []

    try:
        for start in range(0, len(texts), BATCH_SIZE):

            batch = texts[start:start + BATCH_SIZE]

            response = client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=batch,
                config={
                    "task_type": task_type
                }
            )

            if not response.embeddings:
                raise ValueError(
                    "Gemini returned no embeddings."
                )

            if len(response.embeddings) != len(batch):
                raise ValueError(
                    "The number of generated embeddings "
                    "does not match the number of input texts."
                )

            all_embeddings.extend(
                embedding.values
                for embedding in response.embeddings
            )

        return all_embeddings

    except Exception as error:
        raise ValueError(
            f"Embedding generation failed: {str(error)}"
        ) from error


def generate_embedding(text: str, task_type: str):

    embeddings = generate_embeddings(
        [text],
        task_type
    )

    return embeddings[0]


# --------------------------------------------------
# INDEX PDF DOCUMENT
# --------------------------------------------------

def index_document(
    pdf_text: str,
    student_id: int,
    document_id: str
):

    if not pdf_text or not pdf_text.strip():
        raise ValueError("PDF text cannot be empty.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )

    chunks = splitter.split_text(pdf_text)

    if not chunks:
        raise ValueError("No text chunks were generated.")

    print("\n========== INDEXING STARTED ==========")
    print("STUDENT ID:", student_id)
    print("DOCUMENT ID:", document_id)
    print("TOTAL CHUNKS:", len(chunks))

    embeddings = generate_embeddings(
        chunks,
        "RETRIEVAL_DOCUMENT"
    )

    if len(embeddings) != len(chunks):
        raise ValueError(
            "Embedding count does not match chunk count."
        )

    chunk_ids = [
        f"{document_id}_{index}_{uuid.uuid4().hex[:8]}"
        for index in range(len(chunks))
    ]

    metadatas = [
        {
            "student_id": student_id,
            "document_id": document_id,
            "chunk_number": index
        }
        for index in range(len(chunks))
    ]

    collection.add(
        ids=chunk_ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas
    )

    print("INDEXING COMPLETED")
    print("TOTAL CHUNKS:", len(chunks))
    print("======================================\n")

    return {
        "document_id": document_id,
        "total_chunks": len(chunks)
    }


# --------------------------------------------------
# RETRIEVE RELEVANT PDF CHUNKS FOR QUESTIONS
# --------------------------------------------------

def retrieve_relevant_chunks(
    question: str,
    student_id: int,
    document_id: str,
    number_of_results: int = 4
):

    if not question or not question.strip():
        return []

    question_embedding = generate_embedding(
        question,
        "RETRIEVAL_QUERY"
    )

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=number_of_results,
        where={
            "$and": [
                {"student_id": student_id},
                {"document_id": document_id}
            ]
        },
        include=["documents"]
    )

    if not results.get("documents"):
        return []

    if not results["documents"][0]:
        return []

    return results["documents"][0]


# --------------------------------------------------
# RETRIEVE COMPLETE PDF CONTENT FOR TIMETABLE
# --------------------------------------------------

def retrieve_document_content(
    student_id: int,
    document_id: str
):
    """
    Retrieve all chunks belonging to a student's PDF
    and combine them in their original document order.

    This reuses the existing ChromaDB index.
    It does not upload or re-index the PDF.
    """

    if not document_id:
        raise ValueError("Document ID is required.")

    results = collection.get(
        where={
            "$and": [
                {"student_id": student_id},
                {"document_id": document_id}
            ]
        },
        include=[
            "documents",
            "metadatas"
        ]
    )

    documents = results.get("documents") or []
    metadatas = results.get("metadatas") or []

    if not documents:
        return ""

    ordered_chunks = sorted(
        zip(documents, metadatas),
        key=lambda item: item[1].get("chunk_number", 0)
    )

    complete_content = "\n\n".join(
        chunk
        for chunk, metadata in ordered_chunks
        if chunk
    )

    return complete_content
