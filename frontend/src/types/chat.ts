export interface Source {
  document: string;
  section: string;
  snippet: string;
  property_name: string;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  text: string;
  sources?: Source[];
  confidence?: "high" | "medium" | "low";
  matched_properties?: string[];
}

export interface ChatResponse {
  answer: string;
  sources: Source[];
  confidence: "high" | "medium" | "low";
  matched_properties: string[];
  retrieved_chunks: number;
  session_id: string;
  generated_at: string;
}

export interface PropertySummary {
  property_id: string;
  property_name: string;
  city: string;
  property_type: string;
  bedrooms: number;
  bathrooms: number;
  garages: number;
  price: number;
  pets_allowed: boolean | null;
  document_name: string;
}

export interface PropertiesResponse {
  total: number;
  items: PropertySummary[];
}

export interface HealthResponse {
  status: string;
  environment: string;
  azure_openai_configured: boolean;
  azure_search_configured: boolean;
  azure_storage_configured: boolean;
  use_mock_services: boolean;
}

export interface UploadDocumentsResponse {
  uploaded: number;
  filenames: string[];
}
