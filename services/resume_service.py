from io import BytesIO

from docx import Document
from pypdf import PdfReader


def extract_resume_text(filename: str, content: bytes) -> str:
    suffix = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if suffix == "pdf":
        reader = PdfReader(BytesIO(content))
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n".join(pages)
    elif suffix == "docx":
        document = Document(BytesIO(content))
        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        )
    else:
        raise ValueError("Unsupported resume type. Upload a PDF or DOCX file.")

    text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    if len(text.strip()) < 40:
        raise ValueError(
            "No readable resume text was found. This may be a scanned PDF or an "
            "empty document. Upload a text-readable PDF or DOCX."
        )
    return text
