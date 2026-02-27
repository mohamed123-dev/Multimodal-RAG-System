"use client";

import React, { useRef, useState } from "react";
import { Send, Image as ImageIcon, X, Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";
import type { QueryType } from "@/types";

interface ChatInputProps {
  onSend: (content: string, queryType: QueryType, topK: number, image?: File) => void;
  loading: boolean;
  disabled?: boolean;
}

export function ChatInput({ onSend, loading, disabled }: ChatInputProps) {
  const [input, setInput] = useState("");
  const [queryType, setQueryType] = useState<QueryType>("text");
  const [topK, setTopK] = useState(5);
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || loading) return;
    onSend(input.trim(), queryType, topK, selectedImage ?? undefined);
    setInput("");
    setSelectedImage(null);
    setImagePreview(null);
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleTextareaChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInput(e.target.value);
    // Auto-resize
    e.target.style.height = "auto";
    e.target.style.height = `${Math.min(e.target.scrollHeight, 160)}px`;
  };

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setSelectedImage(file);
    setImagePreview(URL.createObjectURL(file));
    setQueryType("hybrid");
  };

  const removeImage = () => {
    setSelectedImage(null);
    setImagePreview(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  return (
    <div className="bg-white border-t border-slate-100 px-4 py-3">
      {/* Image preview */}
      {imagePreview && (
        <div className="mb-2 relative inline-block">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={imagePreview}
            alt="Selected"
            className="h-16 w-16 rounded-lg object-cover border border-slate-200"
          />
          <button
            onClick={removeImage}
            className="absolute -top-1.5 -right-1.5 bg-red-500 text-white rounded-full p-0.5 hover:bg-red-600 transition-colors"
          >
            <X size={10} />
          </button>
        </div>
      )}

      {/* Controls row */}
      <div className="flex items-center gap-2 mb-2">
        <select
          value={queryType}
          onChange={(e) => setQueryType(e.target.value as QueryType)}
          className="text-xs border border-slate-200 rounded-lg px-2 py-1 text-slate-600 bg-white focus:outline-none focus:ring-2 focus:ring-primary-300"
        >
          <option value="text">Text</option>
          <option value="image">Image</option>
          <option value="hybrid">Hybrid</option>
        </select>

        <label className="flex items-center gap-1 text-xs text-slate-500">
          Top-K:
          <input
            type="number"
            min={1}
            max={20}
            value={topK}
            onChange={(e) => setTopK(Number(e.target.value))}
            className="w-12 border border-slate-200 rounded-lg px-1.5 py-1 text-center text-xs focus:outline-none focus:ring-2 focus:ring-primary-300"
          />
        </label>
      </div>

      {/* Input row */}
      <form onSubmit={handleSubmit} className="flex items-end gap-2">
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          className="hidden"
          onChange={handleImageSelect}
        />
        <button
          type="button"
          onClick={() => fileInputRef.current?.click()}
          className={cn(
            "shrink-0 p-2 rounded-xl border transition-colors",
            selectedImage
              ? "border-primary-400 bg-primary-50 text-primary-600"
              : "border-slate-200 text-slate-400 hover:border-primary-300 hover:text-primary-500"
          )}
          title="Attach query image"
        >
          <ImageIcon size={18} />
        </button>

        <textarea
          ref={textareaRef}
          value={input}
          onChange={handleTextareaChange}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question… (Shift+Enter for new line)"
          rows={1}
          disabled={loading || disabled}
          className={cn(
            "flex-1 resize-none rounded-xl border border-slate-200 px-3 py-2",
            "text-sm text-slate-800 placeholder:text-slate-400",
            "focus:outline-none focus:ring-2 focus:ring-primary-300 focus:border-transparent",
            "disabled:opacity-50 disabled:cursor-not-allowed",
            "max-h-40 overflow-y-auto"
          )}
        />

        <button
          type="submit"
          disabled={!input.trim() || loading || disabled}
          className={cn(
            "shrink-0 p-2.5 rounded-xl transition-all",
            !input.trim() || loading || disabled
              ? "bg-slate-100 text-slate-300 cursor-not-allowed"
              : "bg-primary-600 text-white hover:bg-primary-700 shadow-sm hover:shadow-md"
          )}
        >
          {loading ? (
            <Loader2 size={18} className="animate-spin" />
          ) : (
            <Send size={18} />
          )}
        </button>
      </form>
    </div>
  );
}
