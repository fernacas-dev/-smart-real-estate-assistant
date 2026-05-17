from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class PropertyDocument:
    property_id: str
    property_name: str
    document_name: str
    description: str
    features: List[str]
    amenities: List[str]
    rules: List[str]
    location: str
    price_brl: float
    bedrooms: int
    bathrooms: int
    garages: int
    city: str = "Curitiba"
    property_type: str = "property"
    pets_allowed: Optional[bool] = None
    additional_notes: str = ""


@dataclass
class DocumentChunk:
    id: str
    property_id: str
    property_name: str
    document_name: str
    content: str
    page_number: int
    section: str
    city: str
    property_type: str
    amenities: List[str]
    pets_allowed: Optional[bool]
    bedrooms: int
    bathrooms: int
    garages: int
    price: float
    updated_at: str
    content_vector: List[float] = field(default_factory=list)


@dataclass
class SourceAttribution:
    document: str
    section: str
    snippet: str
    property_name: str


@dataclass
class RagAnswer:
    answer: str
    sources: List[SourceAttribution]
    confidence: str
    matched_properties: List[str]
    retrieved_chunks: int
    generated_at: datetime


@dataclass
class ConversationTurn:
    role: str
    message: str
    created_at: datetime


@dataclass
class SearchFilters:
    min_bedrooms: Optional[int] = None
    max_price: Optional[float] = None
    min_price: Optional[float] = None
    pets_allowed: Optional[bool] = None
