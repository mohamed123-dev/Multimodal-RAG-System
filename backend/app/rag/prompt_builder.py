"""
Prompt builder for the RAG pipeline.
Constructs a structured prompt combining the user query with retrieved context.
"""

from __future__ import annotations

from typing import List

from app.models import ModalityType, RetrievedChunk

SYSTEM_PROMPT = """You are a precise, helpful AI assistant.
Answer the user's question using ONLY the provided context.
If the context does not contain enough information, state that clearly.
Always cite the source documents when referencing information.
Be concise, accurate, and factual."""


def build_rag_prompt(query: str, chunks: List[RetrievedChunk]) -> tuple[str, str]:
    """
    Build system and user messages for the LLM.

    Returns
    -------
    (system_message, user_message)
    """
    if not chunks:
        context_block = "No relevant context was found in the knowledge base."
    else:
        context_parts: List[str] = []
        for i, chunk in enumerate(chunks, start=1):
            modality_label = "📄 Text" if chunk.modality == ModalityType.text else "🖼️ Image"
            source_line = f"[{i}] {modality_label} | Source: {chunk.source}"
            if chunk.page_number:
                source_line += f" | Page {chunk.page_number}"
            source_line += f" | Score: {chunk.score:.3f}"
            context_parts.append(f"{source_line}\n{chunk.content}")
        context_block = "\n\n---\n\n".join(context_parts)

    user_message = (
        f"### Context\n\n{context_block}\n\n"
        f"### Question\n\n{query}\n\n"
        f"### Answer"
    )

    return SYSTEM_PROMPT, user_message
