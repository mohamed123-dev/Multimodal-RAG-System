"""
Tests for the TextChunker utility.
"""

import pytest
from app.utils.chunker import TextChunker


def test_short_text_returns_single_chunk():
    chunker = TextChunker(chunk_size=500, chunk_overlap=50)
    text = "Hello world, this is a short text."
    chunks = chunker.chunk(text)
    assert len(chunks) == 1
    assert chunks[0] == text.strip()


def test_long_text_produces_multiple_chunks():
    chunker = TextChunker(chunk_size=10, chunk_overlap=2)
    words = [f"word{i}" for i in range(30)]
    text = " ".join(words)
    chunks = chunker.chunk(text)
    assert len(chunks) > 1


def test_overlap_is_applied():
    chunker = TextChunker(chunk_size=5, chunk_overlap=2)
    words = [f"w{i}" for i in range(12)]
    text = " ".join(words)
    chunks = chunker.chunk(text)
    # Each chunk except the first should start with overlap words from previous
    if len(chunks) > 1:
        prev_end = chunks[0].split()[-2:]
        next_start = chunks[1].split()[:2]
        assert prev_end == next_start


def test_empty_text_returns_empty_list():
    chunker = TextChunker()
    assert chunker.chunk("") == []
    assert chunker.chunk("   ") == []


def test_invalid_overlap_raises():
    with pytest.raises(ValueError):
        TextChunker(chunk_size=100, chunk_overlap=100)
