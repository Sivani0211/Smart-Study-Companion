
import fitz


def extract_resume_text(resume_bytes: bytes) -> str:
    """
    Extract text from an uploaded resume PDF.
    """

    if not resume_bytes:
        raise ValueError("Uploaded resume is empty.")

    try:
        document = fitz.open(
            stream=resume_bytes,
            filetype="pdf"
        )

        extracted_text = []

        for page in document:
            page_text = page.get_text()
            if page_text.strip():
                extracted_text.append(page_text)

        document.close()

        resume_text = "\n".join(extracted_text).strip()

        if not resume_text:
            raise ValueError(
                "No readable text found in the resume PDF."
            )

        return resume_text

    except ValueError:
        raise

    except Exception as e:
        raise ValueError(
            f"Resume processing failed: {str(e)}"
        )
