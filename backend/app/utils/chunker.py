"""
Token-aware text chunker with configurable overlap.
Uses a simple word-count approximation (≈ 1 token per word).
"""

from __future__ import annotations

from typing import List


class TextChunker:
    """
    Splits text into overlapping chunks by approximate token count.

    Parameters
    ----------
    chunk_size:    Target maximum tokens per chunk.
    chunk_overlap: Number of tokens from the previous chunk to repeat.
    """

    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50) -> None:
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size.")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk(self, text: str) -> List[str]:
        """Return a list of text chunks from the input text."""
        if not text or not text.strip():
            return []

        words = text.split()
        if len(words) <= self.chunk_size:
            return [text.strip()]

        chunks: List[str] = []
        start = 0

        while start < len(words):
            end = min(start + self.chunk_size, len(words))
            chunk_words = words[start:end]
            chunk_text = " ".join(chunk_words).strip()
            if chunk_text:
                chunks.append(chunk_text)
            if end == len(words):
                break
            start += self.chunk_size - self.chunk_overlap

        return chunks

    def chunk_documents(self, texts: List[str]) -> List[str]:
        """Chunk multiple documents and return all resulting chunks."""
        all_chunks: List[str] = []
        for text in texts:
            all_chunks.extend(self.chunk(text))
        return all_chunks
