"use client";

import React from "react";
import ReactMarkdown from "react-markdown";
import { FileText, Image as ImageIcon, ChevronDown, ChevronUp, Clock, Zap, Star } from "lucide-react";
import { cn, formatMs } from "@/lib/utils";
import type { ChatMessage } from "@/types";

interface MessageBubbleProps {
  message: ChatMessage;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const [showSources, setShowSources] = React.useState(false);
  const isUser = message.role === "user";

  return (
    <div
      className={cn(
        "flex w-full animate-slide-up",
        isUser ? "justify-end" : "justify-start"
      )}
    >
      <div
        className={cn(
          "max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed shadow-sm",
          isUser
            ? "bg-primary-600 text-white rounded-tr-sm"
            : message.error
            ? "bg-red-50 text-red-800 border border-red-200 rounded-tl-sm"
            : "bg-white text-slate-800 border border-slate-100 rounded-tl-sm"
        )}
      >
        {/* User image preview */}
        {message.imagePreview && (
          <div className="mb-2">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src={message.imagePreview}
              alt="Query image"
              className="max-h-40 rounded-lg object-cover border border-white/20"
            />
          </div>
        )}

        {/* Message content */}
        {isUser ? (
          <p className="whitespace-pre-wrap">{message.content}</p>
        ) : (
          <div className="prose prose-sm prose-slate max-w-none">
            <ReactMarkdown>{message.content}</ReactMarkdown>
          </div>
        )}

        {/* Metrics row */}
        {message.metrics && (
          <div className="mt-2 pt-2 border-t border-slate-100 flex flex-wrap gap-3 text-xs text-slate-400">
            <span className="flex items-center gap-1">
              <Star size={10} />
              {(message.metrics.confidence_score * 100).toFixed(0)}% confidence
            </span>
            <span className="flex items-center gap-1">
              <Clock size={10} />
              {formatMs(message.metrics.total_time_ms)}
            </span>
            <span className="flex items-center gap-1">
              <Zap size={10} />
              {message.metrics.model_used}
            </span>
          </div>
        )}

        {/* Sources toggle */}
        {message.sources && message.sources.length > 0 && (
          <div className="mt-2">
            <button
              onClick={() => setShowSources((v) => !v)}
              className="flex items-center gap-1 text-xs text-primary-500 hover:text-primary-700 transition-colors"
            >
              {showSources ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
              {message.sources.length} source{message.sources.length !== 1 ? "s" : ""} used
            </button>

            {showSources && (
              <div className="mt-2 space-y-1.5 animate-fade-in">
                {message.sources.map((src) => (
                  <div
                    key={src.chunk_id}
                    className="flex items-start gap-2 text-xs text-slate-500 bg-slate-50 rounded-lg px-2 py-1.5"
                  >
                    {src.modality === "text" ? (
                      <FileText size={12} className="shrink-0 mt-0.5 text-blue-400" />
                    ) : (
                      <ImageIcon size={12} className="shrink-0 mt-0.5 text-purple-400" />
                    )}
                    <div className="min-w-0">
                      <span className="font-medium truncate block">{src.source}</span>
                      <span className="text-slate-400">
                        {src.page_number && `Page ${src.page_number} · `}
                        Score: {(src.score * 100).toFixed(1)}%
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Timestamp */}
        <p className={cn(
          "text-[10px] mt-1.5",
          isUser ? "text-primary-200 text-right" : "text-slate-300"
        )}>
          {message.timestamp.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
        </p>
      </div>
    </div>
  );
}
