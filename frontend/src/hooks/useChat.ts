"use client";

import { useState, useCallback, useRef } from "react";
import { v4 as uuidv4 } from "uuid";
import type { ChatMessage, QueryType } from "@/types";
import { queryRAG, queryRAGWithImage } from "@/lib/api";

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  const sendMessage = useCallback(
    async (
      content: string,
      queryType: QueryType = "text",
      topK: number = 5,
      imageFile?: File
    ) => {
      if (!content.trim()) return;

      setError(null);

      // Add user message
      const userMsg: ChatMessage = {
        id: uuidv4(),
        role: "user",
        content,
        timestamp: new Date(),
        imagePreview: imageFile ? URL.createObjectURL(imageFile) : undefined,
      };
      setMessages((prev) => [...prev, userMsg]);
      setLoading(true);

      try {
        let response;
        if (imageFile || queryType === "image" || queryType === "hybrid") {
          response = await queryRAGWithImage(content, topK, imageFile);
        } else {
          response = await queryRAG({ query: content, query_type: queryType, top_k: topK });
        }

        const assistantMsg: ChatMessage = {
          id: uuidv4(),
          role: "assistant",
          content: response.answer,
          timestamp: new Date(),
          sources: response.sources,
          metrics: {
            confidence_score: response.confidence_score,
            retrieval_time_ms: response.retrieval_time_ms,
            llm_time_ms: response.llm_time_ms,
            total_time_ms: response.total_time_ms,
            model_used: response.model_used,
          },
        };
        setMessages((prev) => [...prev, assistantMsg]);
      } catch (err: unknown) {
        const errMsg = err instanceof Error ? err.message : "Query failed.";
        setError(errMsg);
        const errChatMsg: ChatMessage = {
          id: uuidv4(),
          role: "assistant",
          content: `❌ ${errMsg}`,
          timestamp: new Date(),
          error: true,
        };
        setMessages((prev) => [...prev, errChatMsg]);
      } finally {
        setLoading(false);
      }
    },
    []
  );

  const clearMessages = useCallback(() => {
    setMessages([]);
    setError(null);
  }, []);

  return { messages, loading, error, sendMessage, clearMessages };
}
