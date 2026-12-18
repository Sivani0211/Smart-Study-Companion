
import fitz


def extract_text_from_pdf(file_path: str):
    """
    Extract text from every page of a PDF.
    """

    extracted_text = ""

    try:
        pdf_document = fitz.open(file_path)

        for page_number, page in enumerate(pdf_document, start=1):
            page_text = page.get_text()

            extracted_text += (
                f"\n\n--- Page {page_number} ---\n"
                f"{page_text}"
            )

        pdf_document.close()

        return extracted_text

    except Exception as e:
        raise ValueError(f"Could not read PDF: {str(e)}")
