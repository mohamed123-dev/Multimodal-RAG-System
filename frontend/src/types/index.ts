// ── Enums ────────────────────────────────────────────────────────────────────

export type QueryType = "text" | "image" | "hybrid";
export type ModalityType = "text" | "image";

// ── Ingestion ─────────────────────────────────────────────────────────────────

export interface IngestDocumentResponse {
  document_id: string;
  filename: string;
  total_pages: number;
  total_chunks: number;
  message: string;
}

export interface IngestImageResponse {
  image_id: string;
  filename: string;
  width: number;
  height: number;
  message: string;
}

// ── RAG Query ─────────────────────────────────────────────────────────────────

export interface QueryRequest {
  query: string;
  query_type: QueryType;
  top_k: number;
}

export interface SourceReference {
  source: string;
  modality: ModalityType;
  page_number: number | null;
  score: number;
  chunk_id: string;
}

export interface QueryResponse {
  query: string;
  answer: string;
  sources: SourceReference[];
  confidence_score: number;
  retrieval_time_ms: number;
  llm_time_ms: number;
  total_time_ms: number;
  model_used: string;
}

// ── Chat UI ───────────────────────────────────────────────────────────────────

export type MessageRole = "user" | "assistant" | "system";

export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  timestamp: Date;
  sources?: SourceReference[];
  metrics?: {
    confidence_score: number;
    retrieval_time_ms: number;
    llm_time_ms: number;
    total_time_ms: number;
    model_used: string;
  };
  imagePreview?: string;
  error?: boolean;
}

// ── Health / Stats ────────────────────────────────────────────────────────────

export interface HealthResponse {
  status: string;
  version: string;
  services: Record<string, string>;
}

export interface CollectionStats {
  text_chunks: number;
  image_chunks: number;
  total_documents: number;
  total_images: number;
}
