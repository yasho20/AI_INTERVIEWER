from __future__ import annotations

import re


def chunk_resume(text: str, size: int = 900, overlap: int = 150) -> list[str]:
    words = text.split()
    chunks: list[str] = []
    start = 0
    while start < len(words):
        chunk = " ".join(words[start:start + size])
        if chunk:
            chunks.append(chunk)
        start += max(size - overlap, 1)
    return chunks


def retrieve_resume_chunks(
    text: str,
    query: str,
    limit: int = 3,
) -> list[str]:
    chunks = chunk_resume(text)
    if len(chunks) <= limit:
        return chunks

    def tokens(value: str) -> set[str]:
        return {
            token
            for token in re.findall(r"[a-zA-Z0-9+#.]+", value.lower())
            if len(token) > 2
        }

    query_tokens = tokens(query)
    scored = []
    for chunk in chunks:
        overlap = len(query_tokens.intersection(tokens(chunk)))
        scored.append((overlap, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in scored[:limit]]
