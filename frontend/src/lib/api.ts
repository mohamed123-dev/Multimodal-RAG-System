import axios, { AxiosInstance, AxiosError } from "axios";
import type {
  CollectionStats,
  HealthResponse,
  IngestDocumentResponse,
  IngestImageResponse,
  QueryRequest,
  QueryResponse,
} from "@/types";

const BASE_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") ||
  "http://localhost:8000";

const api: AxiosInstance = axios.create({
  baseURL: `${BASE_URL}/api/v1`,
  timeout: 120_000, // 2 min for large LLM responses
  headers: { "Content-Type": "application/json" },
});

// ── Response interceptor for structured errors ────────────────────────────────
api.interceptors.response.use(
  (res) => res,
  (error: AxiosError<{ detail: string }>) => {
    const detail =
      error.response?.data?.detail ||
      error.message ||
      "An unexpected error occurred";
    throw new Error(detail);
  }
);

// ── Health ────────────────────────────────────────────────────────────────────

export async function fetchHealth(): Promise<HealthResponse> {
  const { data } = await api.get<HealthResponse>("/health");
  return data;
}

export async function fetchStats(): Promise<CollectionStats> {
  const { data } = await api.get<CollectionStats>("/stats");
  return data;
}

// ── Ingestion ─────────────────────────────────────────────────────────────────

export async function uploadDocument(
  file: File
): Promise<IngestDocumentResponse> {
  const form = new FormData();
  form.append("file", file);
  const { data } = await api.post<IngestDocumentResponse>(
    "/documents/upload",
    form,
    { headers: { "Content-Type": "multipart/form-data" } }
  );
  return data;
}

export async function uploadImage(
  file: File
): Promise<IngestImageResponse> {
  const form = new FormData();
  form.append("file", file);
  const { data } = await api.post<IngestImageResponse>(
    "/images/upload",
    form,
    { headers: { "Content-Type": "multipart/form-data" } }
  );
  return data;
}

// ── RAG Query ─────────────────────────────────────────────────────────────────

export async function queryRAG(
  request: QueryRequest
): Promise<QueryResponse> {
  const { data } = await api.post<QueryResponse>("/rag/query", request);
  return data;
}

export async function queryRAGWithImage(
  query: string,
  topK: number,
  image?: File
): Promise<QueryResponse> {
  const form = new FormData();
  form.append("query", query);
  form.append("query_type", "hybrid");
  form.append("top_k", String(topK));
  if (image) form.append("image", image);

  const { data } = await api.post<QueryResponse>(
    "/rag/query-with-image",
    form,
    { headers: { "Content-Type": "multipart/form-data" } }
  );
  return data;
}
