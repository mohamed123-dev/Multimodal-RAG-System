"use client";

import React, { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { FileText, Image as ImageIcon, Upload, CheckCircle2, XCircle, Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";
import { useFileUpload } from "@/hooks/useFileUpload";

export function UploadPanel() {
  const { docUpload, imgUpload, uploadPDF, uploadImg, resetDocUpload, resetImgUpload } =
    useFileUpload();

  // ── PDF drop zone ──────────────────────────────────────────────────────
  const onDropPDF = useCallback(
    async (files: File[]) => {
      if (files[0]) await uploadPDF(files[0]).catch(() => null);
    },
    [uploadPDF]
  );
  const pdfDrop = useDropzone({
    onDrop: onDropPDF,
    accept: { "application/pdf": [".pdf"] },
    maxFiles: 1,
  });

  // ── Image drop zone ────────────────────────────────────────────────────
  const onDropImage = useCallback(
    async (files: File[]) => {
      if (files[0]) await uploadImg(files[0]).catch(() => null);
    },
    [uploadImg]
  );
  const imgDrop = useDropzone({
    onDrop: onDropImage,
    accept: { "image/*": [".jpg", ".jpeg", ".png", ".webp", ".bmp"] },
    maxFiles: 1,
  });

  return (
    <div className="flex flex-col gap-4">
      <h2 className="text-sm font-semibold text-slate-700 uppercase tracking-wider">
        Knowledge Base
      </h2>

      {/* PDF Upload */}
      <DropZone
        label="Upload PDF"
        icon={<FileText size={20} />}
        accept="PDF documents"
        dropzone={pdfDrop}
        state={docUpload}
        onReset={resetDocUpload}
        successDetail={(r) =>
          "total_chunks" in r
            ? `${r.total_chunks} chunks · ${r.total_pages} pages`
            : ""
        }
      />

      {/* Image Upload */}
      <DropZone
        label="Upload Image"
        icon={<ImageIcon size={20} />}
        accept="JPEG, PNG, WebP"
        dropzone={imgDrop}
        state={imgUpload}
        onReset={resetImgUpload}
        successDetail={(r) =>
          "width" in r ? `${r.width}×${r.height}px` : ""
        }
      />
    </div>
  );
}

// ── Generic Drop Zone ─────────────────────────────────────────────────────────

type AnyUploadResult = import("@/types").IngestDocumentResponse | import("@/types").IngestImageResponse;
type UploadState = import("@/hooks/useFileUpload").UploadState;

interface DropZoneProps {
  label: string;
  icon: React.ReactNode;
  accept: string;
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  dropzone: any;
  state: UploadState;
  onReset: () => void;
  successDetail: (r: AnyUploadResult) => string;
}

function DropZone({ label, icon, accept, dropzone, state, onReset, successDetail }: DropZoneProps) {
  const { getRootProps, getInputProps, isDragActive } = dropzone;
  const isUploading = state.status === "uploading";
  const isSuccess = state.status === "success";
  const isError = state.status === "error";

  return (
    <div className="rounded-xl border border-slate-200 overflow-hidden">
      <div
        {...getRootProps()}
        className={cn(
          "cursor-pointer p-4 transition-all",
          isDragActive
            ? "bg-primary-50 border-primary-400"
            : isSuccess
            ? "bg-green-50"
            : isError
            ? "bg-red-50"
            : "bg-slate-50 hover:bg-slate-100"
        )}
      >
        <input {...getInputProps()} />
        <div className="flex items-center gap-3">
          <span
            className={cn(
              "p-2 rounded-lg",
              isSuccess ? "bg-green-100 text-green-600" :
              isError ? "bg-red-100 text-red-500" :
              "bg-white text-slate-500 shadow-sm"
            )}
          >
            {isUploading ? (
              <Loader2 size={20} className="animate-spin text-primary-500" />
            ) : isSuccess ? (
              <CheckCircle2 size={20} />
            ) : isError ? (
              <XCircle size={20} />
            ) : (
              icon
            )}
          </span>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-slate-700">{label}</p>
            {isUploading && (
              <p className="text-xs text-primary-500">Processing…</p>
            )}
            {isSuccess && state.status === "success" && (
              <p className="text-xs text-green-600 truncate">
                ✓ {state.result.filename} · {successDetail(state.result)}
              </p>
            )}
            {isError && state.status === "error" && (
              <p className="text-xs text-red-500 truncate">{state.message}</p>
            )}
            {!isUploading && !isSuccess && !isError && (
              <p className="text-xs text-slate-400">
                {isDragActive ? "Drop here…" : `Drop or click · ${accept}`}
              </p>
            )}
          </div>
          {(isSuccess || isError) && (
            <button
              onClick={(e) => { e.stopPropagation(); onReset(); }}
              className="text-xs text-slate-400 hover:text-slate-600 shrink-0"
            >
              Reset
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
