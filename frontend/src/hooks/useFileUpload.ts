"use client";

import { useState, useCallback } from "react";
import { uploadDocument, uploadImage } from "@/lib/api";
import type { IngestDocumentResponse, IngestImageResponse } from "@/types";

export type UploadState =
  | { status: "idle" }
  | { status: "uploading"; progress: number }
  | { status: "success"; result: IngestDocumentResponse | IngestImageResponse }
  | { status: "error"; message: string };

export function useFileUpload() {
  const [docUpload, setDocUpload] = useState<UploadState>({ status: "idle" });
  const [imgUpload, setImgUpload] = useState<UploadState>({ status: "idle" });

  const uploadPDF = useCallback(async (file: File) => {
    setDocUpload({ status: "uploading", progress: 0 });
    try {
      const result = await uploadDocument(file);
      setDocUpload({ status: "success", result });
      return result;
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Upload failed";
      setDocUpload({ status: "error", message: msg });
      throw err;
    }
  }, []);

  const uploadImg = useCallback(async (file: File) => {
    setImgUpload({ status: "uploading", progress: 0 });
    try {
      const result = await uploadImage(file);
      setImgUpload({ status: "success", result });
      return result;
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Upload failed";
      setImgUpload({ status: "error", message: msg });
      throw err;
    }
  }, []);

  const resetDocUpload = () => setDocUpload({ status: "idle" });
  const resetImgUpload = () => setImgUpload({ status: "idle" });

  return { docUpload, imgUpload, uploadPDF, uploadImg, resetDocUpload, resetImgUpload };
}
