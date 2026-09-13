from pathlib import Path
from fastapi import UploadFile
from pypdf import PdfReader
from docx import Document

BASE_DIR = Path(__file__).resolve().parents[2]
STORAGE = BASE_DIR / "data" / "storage"
STORAGE.mkdir(parents=True, exist_ok=True)

def extract_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(f"[Page {i}]\n{text}")
    return "\n\n".join(pages)

def extract_docx(path: Path) -> str:
    doc = Document(str(path))
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

def extract_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")

async def save_and_extract(file: UploadFile):
    safe_name = Path(file.filename or "document").name
    destination = STORAGE / safe_name
    data = await file.read()
    destination.write_bytes(data)

    suffix = destination.suffix.lower()
    if suffix == ".pdf":
        text = extract_pdf(destination)
    elif suffix == ".docx":
        text = extract_docx(destination)
    else:
        text = extract_text_file(destination)

    if not text.strip():
        raise ValueError("No readable text was found in the uploaded document.")

    return destination, text
