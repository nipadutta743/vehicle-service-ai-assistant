import re

def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120):
    """Simple word-based chunking with overlap."""
    words = re.findall(r"\S+", text)
    chunks = []
    start = 0

    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end]).strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(words):
            break
        start = max(0, end - overlap)

    return chunks
