from pathlib import Path
import pymupdf


class UnsupportedFileTypeError(ValueError):
    pass


def extract_text_from_bytes(filename: str, content: bytes):
    ext = Path(filename).suffix.lower()
    if ext == ".txt":
        text = content.decode("utf-8", errors="ignore")
        return text, "txt"
    elif ext == ".pdf":
        text = ""

        with pymupdf.open(stream=content, filetype="pdf") as doc:
            for page in doc:
                text += page.get_text()
        return text, "pdf"
    else:
        raise UnsupportedFileTypeError(
            "Only PDF and TXT files are allowed."
        )