from io import BytesIO

from docx import Document

from services.resume_service import extract_resume_text


def test_extract_docx_resume(tmp_path):
    document = Document()
    document.add_paragraph("Asha Sharma")
    document.add_paragraph("Python Developer with Django and SQL project experience.")
    destination = tmp_path / "resume.docx"
    document.save(destination)
    text = extract_resume_text(destination.name, destination.read_bytes())
    assert "Asha Sharma" in text
    assert "Django" in text


def test_unsupported_file_rejected():
    try:
        extract_resume_text("resume.txt", b"plain text")
    except ValueError as exc:
        assert "Unsupported resume type" in str(exc)
    else:
        raise AssertionError("Unsupported resume type should be rejected")
