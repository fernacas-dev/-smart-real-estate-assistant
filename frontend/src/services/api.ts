import axios from "axios";

import type { ChatResponse, HealthResponse, PropertiesResponse, UploadDocumentsResponse } from "../types/chat";

declare global {
  interface Window {
    __APP_CONFIG__?: {
      apiBaseUrl?: string;
    };
  }
}

const api = axios.create({
  baseURL: window.__APP_CONFIG__?.apiBaseUrl ?? "http://localhost:8000",
});

export async function fetchHealth(): Promise<HealthResponse> {
  const { data } = await api.get<HealthResponse>("/api/health");
  return data;
}

export async function fetchProperties(): Promise<PropertiesResponse> {
  const { data } = await api.get<PropertiesResponse>("/api/properties");
  return data;
}

export async function reingestDocuments() {
  const { data } = await api.post("/api/ingest");
  return data;
}

export async function sendChatMessage(message: string, sessionId?: string): Promise<ChatResponse> {
  const { data } = await api.post<ChatResponse>("/api/chat", {
    message,
    session_id: sessionId,
  });
  return data;
}

export async function uploadDocuments(files: File[]): Promise<UploadDocumentsResponse> {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));
  const { data } = await api.post<UploadDocumentsResponse>("/api/ingest/upload", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  return data;
}
