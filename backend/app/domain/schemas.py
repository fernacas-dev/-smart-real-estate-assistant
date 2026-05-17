from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    environment: str
    azure_openai_configured: bool
    azure_search_configured: bool
    azure_storage_configured: bool
    use_mock_services: bool


class PropertySummary(BaseModel):
    property_id: str
    property_name: str
    city: str
    property_type: str
    bedrooms: int
    bathrooms: int
    garages: int
    price: float
    pets_allowed: Optional[bool] = None
    document_name: str


class PropertiesResponse(BaseModel):
    total: int
    items: List[PropertySummary]


class IngestResponse(BaseModel):
    documents_processed: int
    chunks_created: int
    indexed: int


class UploadDocumentsResponse(BaseModel):
    uploaded: int
    filenames: List[str]


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=4000)
    session_id: Optional[str] = Field(default=None, max_length=100)


class SourceResponse(BaseModel):
    document: str
    section: str
    snippet: str
    property_name: str


class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceResponse]
    confidence: Literal["high", "medium", "low"]
    matched_properties: List[str]
    retrieved_chunks: int
    session_id: str
    generated_at: datetime
