"use client";

import React, { useEffect, useRef } from "react";
import { Bot, Trash2, Brain } from "lucide-react";
import { MessageBubble } from "@/components/MessageBubble";
import { ChatInput } from "@/components/ChatInput";
import { UploadPanel } from "@/components/UploadPanel";
import { StatsPanel } from "@/components/StatsPanel";
import { TypingIndicator } from "@/components/TypingIndicator";
import { useChat } from "@/hooks/useChat";

export default function Home() {
  const { messages, loading, sendMessage, clearMessages } = useChat();
  const bottomRef = useRef<HTMLDivElement>(null);

  // Auto-scroll on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  return (
    <div className="flex h-screen overflow-hidden bg-surface-50">
      {/* ── Sidebar ──────────────────────────────────────────────────────── */}
      <aside className="hidden lg:flex flex-col w-72 xl:w-80 border-r border-slate-200 bg-white">
        {/* Logo */}
        <div className="flex items-center gap-2.5 px-5 py-4 border-b border-slate-100">
          <div className="p-1.5 rounded-lg bg-primary-600">
            <Brain size={18} className="text-white" />
          </div>
          <div>
            <h1 className="text-sm font-bold text-slate-800">Multimodal RAG</h1>
            <p className="text-xs text-slate-400">PDF · Image · AI</p>
          </div>
        </div>

        {/* Upload panel */}
        <div className="flex-1 overflow-y-auto p-4 space-y-6 scrollbar-thin">
          <UploadPanel />
          <div className="border-t border-slate-100 pt-4">
            <StatsPanel />
          </div>
        </div>
      </aside>

      {/* ── Main chat area ────────────────────────────────────────────────── */}
      <main className="flex flex-1 flex-col min-w-0">
        {/* Header */}
        <header className="flex items-center justify-between px-4 py-3 bg-white border-b border-slate-100 shadow-sm">
          <div className="flex items-center gap-2">
            <div className="lg:hidden p-1.5 rounded-lg bg-primary-600">
              <Brain size={16} className="text-white" />
            </div>
            <div>
              <h1 className="text-sm font-semibold text-slate-800">Multimodal RAG System</h1>
              <p className="text-xs text-slate-400 hidden sm:block">
                Ask questions about your documents and images
              </p>
            </div>
          </div>

          {messages.length > 0 && (
            <button
              onClick={clearMessages}
              className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-red-500 transition-colors px-2 py-1 rounded-lg hover:bg-red-50"
            >
              <Trash2 size={13} />
              Clear chat
            </button>
          )}
        </header>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4 scrollbar-thin">
          {messages.length === 0 ? (
            <EmptyState />
          ) : (
            messages.map((msg) => (
              <MessageBubble key={msg.id} message={msg} />
            ))
          )}
          {loading && <TypingIndicator />}
          <div ref={bottomRef} />
        </div>

        {/* Input */}
        <ChatInput onSend={sendMessage} loading={loading} />
      </main>
    </div>
  );
}

function EmptyState() {
  return (
    <div className="flex flex-col items-center justify-center h-full text-center px-4 py-16 animate-fade-in">
      <div className="w-16 h-16 rounded-2xl bg-primary-50 flex items-center justify-center mb-4">
        <Bot size={32} className="text-primary-500" />
      </div>
      <h2 className="text-lg font-semibold text-slate-700 mb-2">
        Multimodal RAG System
      </h2>
      <p className="text-sm text-slate-500 max-w-sm leading-relaxed mb-6">
        Upload PDFs or images in the sidebar, then ask questions. I&apos;ll search your
        knowledge base and provide grounded answers with source citations.
      </p>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 w-full max-w-lg">
        {[
          { icon: "📄", title: "PDF Ingestion", desc: "Upload & chunk documents" },
          { icon: "🖼️", title: "Image Search", desc: "CLIP-powered visual retrieval" },
          { icon: "🤖", title: "Grounded Answers", desc: "Cite sources automatically" },
        ].map((item) => (
          <div
            key={item.title}
            className="bg-white border border-slate-100 rounded-xl p-3 text-left shadow-sm"
          >
            <span className="text-xl">{item.icon}</span>
            <p className="text-xs font-semibold text-slate-700 mt-1">{item.title}</p>
            <p className="text-xs text-slate-400">{item.desc}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
