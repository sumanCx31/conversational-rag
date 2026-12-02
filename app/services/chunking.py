
import re
from typing import Literal
from app.core.config import get_settings


ChunkStrategy = Literal["recursive", "sentence"]

def recursive_chunk_text(
    text: str,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None
):
    settings = get_settings()
    size = chunk_size or settings.CHUNK_SIZE
    overlap = chunk_overlap if chunk_overlap is not None else settings.CHUNK_OVERLAP

    if size <= 0:
        raise ValueError("Chunk size must be greater than 0")

    if overlap < 0 or overlap >= size:
        raise ValueError("Overlap must be smaller than chunk size")

    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []

    separators = [". ", "! ", "? ", "; ", ", ", " "]
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            for separator in separators:
                position = text.rfind(separator, start + size // 2, end)
                if position != -1:
                    end = position + len(separator)
                    break

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks

def sentence_chunk_text(
    text: str,
    max_chars: int | None = None,
    overlap_sentences: int = 1
) -> list[str]:

    settings = get_settings()
    limit = max_chars if max_chars is not None else settings.CHUNK_SIZE
    if limit <= 0:
        raise ValueError("Maximum characters must be greater than 0")

    if overlap_sentences < 0:
        raise ValueError("Overlap cannot be negative")
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks = []
    current_chunk = []

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        current_text = " ".join(current_chunk)
        if current_chunk and len(current_text) + len(sentence) + 1 > limit:
            chunks.append(current_text)
            if overlap_sentences > 0:
                current_chunk = current_chunk[-overlap_sentences:]
            else:
                current_chunk = []

        current_chunk.append(sentence)

    if current_chunk:
        chunks.append(" ".join(current_chunk))
    return chunks

def chunk_text(
    text: str,
    strategy: ChunkStrategy = "recursive"
):

    if strategy == "recursive":
        return recursive_chunk_text(text)

    elif strategy == "sentence":
        return sentence_chunk_text(text)

    else:
        raise ValueError("Invalid chunking strategy")
