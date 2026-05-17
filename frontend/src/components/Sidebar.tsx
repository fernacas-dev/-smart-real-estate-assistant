import type { ChangeEvent } from "react";
import { useEffect, useRef, useState } from "react";

import { fetchHealth, fetchProperties, reingestDocuments, uploadDocuments } from "../services/api";
import type { HealthResponse, PropertySummary } from "../types/chat";

export function Sidebar() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [properties, setProperties] = useState<PropertySummary[]>([]);
  const [refreshing, setRefreshing] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadMessage, setUploadMessage] = useState<string>("");
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  async function loadData() {
    const [healthData, propertiesData] = await Promise.all([fetchHealth(), fetchProperties()]);
    setHealth(healthData);
    setProperties(propertiesData.items);
  }

  useEffect(() => {
    void loadData();
  }, []);

  async function handleReingest() {
    setRefreshing(true);
    try {
      await reingestDocuments();
      await loadData();
    } finally {
      setRefreshing(false);
    }
  }

  async function handleUpload(event: ChangeEvent<HTMLInputElement>) {
    const selectedFiles = Array.from(event.target.files ?? []);
    if (!selectedFiles.length) return;

    setUploading(true);
    setUploadMessage("");
    try {
      const result = await uploadDocuments(selectedFiles);
      await reingestDocuments();
      await loadData();
      setUploadMessage(`${result.uploaded} file(s) uploaded: ${result.filenames.join(", ")}`);
    } catch (error) {
      setUploadMessage("Upload failed. Please use Markdown files and verify the backend is running.");
    } finally {
      setUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    }
  }

  return (
    <aside className="flex h-full flex-col gap-5 rounded-[32px] bg-ink p-5 text-white shadow-panel">
      <div>
        <p className="mb-2 text-xs font-semibold uppercase tracking-[0.25em] text-sand">Portfolio MVP</p>
        <h1 className="m-0 text-3xl font-extrabold leading-tight">Smart Real Estate Assistant</h1>
        <p className="mt-3 text-sm leading-6 text-slate-200">
          A Retrieval-Augmented Generation chatbot for property discovery, grounded entirely in indexed listing documents.
        </p>
      </div>

      <div className="rounded-[28px] bg-white/10 p-4">
        <div className="flex items-center justify-between">
          <h2 className="m-0 text-sm font-semibold uppercase tracking-[0.2em] text-sand">System status</h2>
          <span className="rounded-full bg-emerald-400/20 px-3 py-1 text-xs font-semibold text-emerald-200">
            {health?.status ?? "loading"}
          </span>
        </div>
        <div className="mt-4 space-y-2 text-sm text-slate-200">
          <p className="m-0">Mode: {health?.use_mock_services ? "Mock-ready local demo" : "Azure connected"}</p>
          <p className="m-0">OpenAI: {health?.azure_openai_configured ? "Configured" : "Not configured"}</p>
          <p className="m-0">Search: {health?.azure_search_configured ? "Configured" : "Not configured"}</p>
          <p className="m-0">Storage: {health?.azure_storage_configured ? "Configured" : "Not configured"}</p>
        </div>
        <button
          type="button"
          onClick={() => void handleReingest()}
          disabled={refreshing}
          className="mt-4 w-full rounded-full bg-white px-4 py-3 text-sm font-semibold text-ink transition hover:bg-slate-100 disabled:opacity-50"
        >
          {refreshing ? "Reindexing..." : "Rebuild search index"}
        </button>
      </div>

      <div className="rounded-[28px] bg-white/10 p-4">
        <h2 className="m-0 text-sm font-semibold uppercase tracking-[0.2em] text-sand">Upload documents</h2>
        <p className="mt-3 text-sm leading-6 text-slate-200">
          Add new property Markdown files and rebuild the portfolio index directly from the UI.
        </p>
        <input
          ref={fileInputRef}
          type="file"
          accept=".md,text/markdown"
          multiple
          onChange={(event) => void handleUpload(event)}
          className="mt-4 block w-full text-sm text-slate-200 file:mr-4 file:rounded-full file:border-0 file:bg-white file:px-4 file:py-2 file:font-semibold file:text-ink hover:file:bg-slate-100"
        />
        <p className="mt-3 min-h-10 text-sm text-slate-200">{uploading ? "Uploading and reindexing..." : uploadMessage}</p>
      </div>

      <div className="flex-1 rounded-[28px] bg-white/10 p-4">
        <h2 className="m-0 text-sm font-semibold uppercase tracking-[0.2em] text-sand">Indexed properties</h2>
        <div className="mt-4 space-y-3">
          {properties.map((property) => (
            <div key={property.property_id} className="rounded-2xl bg-white/10 p-4">
              <p className="m-0 text-base font-semibold">{property.property_name}</p>
              <p className="mt-1 text-sm text-slate-200">
                {property.bedrooms} bed • {property.bathrooms} bath • {property.garages} garage
              </p>
              <p className="mt-2 text-sm text-slate-300">
                BRL {Intl.NumberFormat("pt-BR").format(property.price)} • {property.city}
              </p>
            </div>
          ))}
        </div>
      </div>
    </aside>
  );
}
