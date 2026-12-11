import re
import logging
from pathlib import Path
from pypdf import PdfReader
from docx import Document

logger = logging.getLogger("complaint_processor")


def discover_files(data_dir: Path, supported_extensions: list[str]) -> tuple[list[Path], list[Path]]:
    # split the files of the data folder and all its sub-folders into (supported, skipped)
    if not data_dir.exists():
        raise FileNotFoundError(f"Data folder not found at: {data_dir}")

    supported, skipped = [], []
    for path in sorted(data_dir.rglob("*")):
        if not path.is_file():
            continue
        # ignore hidden files/folders and temporary Office files like ~$complaint.docx
        relative_parts = path.relative_to(data_dir).parts
        if any(part.startswith(".") for part in relative_parts) or path.name.startswith("~$"):
            continue
        if path.suffix.lower() in supported_extensions:
            supported.append(path)
        else:
            skipped.append(path)

    return supported, skipped


def clean_text(text: str) -> str:
    text = text.replace("\x00", " ").replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    cleaned = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", cleaned).strip()


def read_txt(file_path: Path) -> str:
    try:
        return file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        # files saved from Notepad/Excel on Windows are often not utf-8
        logger.warning(f"[{file_path.name}] not utf-8, reading as latin-1")
        return file_path.read_text(encoding="latin-1")


def read_pdf(file_path: Path) -> str:
    reader = PdfReader(str(file_path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def read_docx(file_path: Path) -> str:
    doc = Document(str(file_path))
    parts = [p.text for p in doc.paragraphs]

    # complaint forms often keep details inside tables
    for table in doc.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text.strip() for cell in row.cells))

    return "\n".join(parts)


def load_document(file_path: Path, max_characters: int = 12000) -> str:
    # read the text of a .txt / .pdf / .docx file, raises an error for unreadable or empty files
    readers = {".txt": read_txt, ".pdf": read_pdf, ".docx": read_docx}
    extension = file_path.suffix.lower()

    if extension not in readers:
        raise ValueError(f"Unsupported file format: {extension}")

    try:
        text = clean_text(readers[extension](file_path))
    except Exception as e:
        raise ValueError(f"Could not read {file_path.name}: {e}") from e

    if not text:
        raise ValueError(f"No readable text found in {file_path.name}")

    if len(text) > max_characters:
        logger.warning(f"[{file_path.name}] text cut from {len(text)} to {max_characters} characters")

    return text[:max_characters]
