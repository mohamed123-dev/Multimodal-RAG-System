"""
Tests for prompt builder.
"""

from app.models import ModalityType, RetrievedChunk
from app.rag.prompt_builder import build_rag_prompt


def _make_chunk(cid: str, content: str, modality: ModalityType, score: float) -> RetrievedChunk:
    return RetrievedChunk(
        chunk_id=cid,
        content=content,
        modality=modality,
        source="test.pdf",
        page_number=1,
        score=score,
    )


def test_prompt_contains_query():
    query = "What is machine learning?"
    chunks = [_make_chunk("c1", "ML is a field of AI.", ModalityType.text, 0.9)]
    _, user_msg = build_rag_prompt(query, chunks)
    assert query in user_msg


def test_prompt_contains_context():
    chunks = [_make_chunk("c1", "This is context text.", ModalityType.text, 0.8)]
    _, user_msg = build_rag_prompt("test query", chunks)
    assert "This is context text." in user_msg


def test_prompt_with_no_chunks():
    _, user_msg = build_rag_prompt("test query", [])
    assert "No relevant context" in user_msg


def test_prompt_labels_image_chunks():
    chunks = [_make_chunk("i1", "[Image content]", ModalityType.image, 0.7)]
    _, user_msg = build_rag_prompt("test query", chunks)
    assert "Image" in user_msg
