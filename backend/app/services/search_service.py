from __future__ import annotations

import math
import re
from typing import Dict, List

try:
    from azure.core.credentials import AzureKeyCredential
    from azure.search.documents import SearchClient
    from azure.search.documents.indexes import SearchIndexClient
    from azure.search.documents.indexes.models import (
        ExhaustiveKnnAlgorithmConfiguration,
        SearchField,
        SearchFieldDataType,
        SearchIndex,
        SearchableField,
        SemanticConfiguration,
        SemanticField,
        SemanticPrioritizedFields,
        SemanticSearch,
        SimpleField,
        VectorSearch,
        VectorSearchProfile,
    )
    from azure.search.documents.models import VectorizedQuery
except ModuleNotFoundError:  # pragma: no cover
    AzureKeyCredential = None
    SearchClient = None
    SearchIndexClient = None
    ExhaustiveKnnAlgorithmConfiguration = None
    SearchField = None
    SearchFieldDataType = None
    SearchIndex = None
    SearchableField = None
    SemanticConfiguration = None
    SemanticField = None
    SemanticPrioritizedFields = None
    SemanticSearch = None
    SimpleField = None
    VectorSearch = None
    VectorSearchProfile = None
    VectorizedQuery = None

from app.core.config import Settings
from app.domain.models import DocumentChunk, SearchFilters


class SearchService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._documents: Dict[str, DocumentChunk] = {}
        self._index_client = None
        self._search_client = None

        if SearchClient and not settings.use_mock_services and settings.azure_search_configured:
            credential = AzureKeyCredential(settings.azure_search_api_key)
            self._index_client = SearchIndexClient(settings.azure_search_endpoint, credential)
            self._search_client = SearchClient(
                endpoint=settings.azure_search_endpoint,
                index_name=settings.azure_search_index_name,
                credential=credential,
            )

    def create_index_if_not_exists(self, vector_dimensions: int = 64) -> None:
        if not self._index_client:
            return

        field_names = [index.name for index in self._index_client.list_index_names()]
        if self.settings.azure_search_index_name in field_names:
            return

        index = SearchIndex(
            name=self.settings.azure_search_index_name,
            fields=[
                SimpleField(name="id", type=SearchFieldDataType.String, key=True),
                SimpleField(name="property_id", type=SearchFieldDataType.String, filterable=True),
                SearchableField(name="property_name", type=SearchFieldDataType.String, filterable=True, sortable=True),
                SearchableField(name="document_name", type=SearchFieldDataType.String, filterable=True),
                SearchableField(name="content", type=SearchFieldDataType.String),
                SearchField(
                    name="content_vector",
                    type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                    searchable=True,
                    vector_search_dimensions=vector_dimensions,
                    vector_search_profile_name="default-vector-profile",
                ),
                SimpleField(name="page_number", type=SearchFieldDataType.Int32, filterable=True),
                SearchableField(name="section", type=SearchFieldDataType.String, filterable=True),
                SearchableField(name="city", type=SearchFieldDataType.String, filterable=True),
                SearchableField(name="property_type", type=SearchFieldDataType.String, filterable=True),
                SearchField(
                    name="amenities",
                    type=SearchFieldDataType.Collection(SearchFieldDataType.String),
                    searchable=True,
                    filterable=True,
                ),
                SimpleField(name="pets_allowed", type=SearchFieldDataType.Boolean, filterable=True, facetable=True),
                SimpleField(name="bedrooms", type=SearchFieldDataType.Int32, filterable=True, facetable=True),
                SimpleField(name="bathrooms", type=SearchFieldDataType.Int32, filterable=True, facetable=True),
                SimpleField(name="garages", type=SearchFieldDataType.Int32, filterable=True, facetable=True),
                SimpleField(name="price", type=SearchFieldDataType.Double, filterable=True, sortable=True),
                SimpleField(name="updated_at", type=SearchFieldDataType.String, filterable=True, sortable=True),
            ],
            vector_search=VectorSearch(
                algorithms=[ExhaustiveKnnAlgorithmConfiguration(name="default-exhaustive-knn")],
                profiles=[
                    VectorSearchProfile(
                        name="default-vector-profile",
                        algorithm_configuration_name="default-exhaustive-knn",
                    )
                ],
            ),
            semantic_search=SemanticSearch(
                configurations=[
                    SemanticConfiguration(
                        name="default-semantic-config",
                        prioritized_fields=SemanticPrioritizedFields(
                            title_field=SemanticField(field_name="property_name"),
                            content_fields=[SemanticField(field_name="content")],
                            keywords_fields=[SemanticField(field_name="amenities")],
                        ),
                    )
                ]
            ),
        )
        self._index_client.create_index(index)

    def upload_documents(self, chunks: List[DocumentChunk]) -> int:
        if self._search_client:
            payload = [chunk.__dict__ for chunk in chunks]
            results = self._search_client.upload_documents(documents=payload)
            return sum(1 for item in results if item.succeeded)

        self._documents = {}
        for chunk in chunks:
            self._documents[chunk.id] = chunk
        return len(chunks)

    def search_relevant_chunks(
        self,
        query: str,
        query_vector: List[float],
        top_k: int = 5,
        filters: SearchFilters | None = None,
    ) -> List[DocumentChunk]:
        if self._search_client:
            vector_query = VectorizedQuery(vector=query_vector, k_nearest_neighbors=top_k, fields="content_vector")
            filter_expression = self._build_azure_filter(filters)
            results = self._search_client.search(
                search_text=query,
                vector_queries=[vector_query],
                top=top_k,
                semantic_configuration_name="default-semantic-config",
                query_type="semantic",
                filter=filter_expression,
            )
            items: List[DocumentChunk] = []
            for result in results:
                items.append(
                    DocumentChunk(
                        **{key: result.get(key) for key in result.keys() if key != "@search.score"},
                        content_vector=result.get("content_vector") or [],
                    )
                )
            return items

        scored = []
        for chunk in self._documents.values():
            if not self._matches_filters(chunk, filters):
                continue
            similarity = self._cosine_similarity(query_vector, chunk.content_vector)
            text_score = self._lexical_overlap(query, chunk.content)
            score = similarity * 0.75 + text_score * 0.25
            scored.append((score, chunk))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [chunk for score, chunk in scored[:top_k] if score > 0]

    def list_properties(self) -> List[dict]:
        if self._search_client:
            results = self._search_client.search(search_text="*", select=["property_id", "property_name", "city", "property_type", "bedrooms", "bathrooms", "garages", "price", "pets_allowed", "document_name"], top=100)
            unique: Dict[str, dict] = {}
            for result in results:
                unique[result["property_id"]] = {
                    "property_id": result["property_id"],
                    "property_name": result["property_name"],
                    "city": result["city"],
                    "property_type": result["property_type"],
                    "bedrooms": result["bedrooms"],
                    "bathrooms": result["bathrooms"],
                    "garages": result["garages"],
                    "price": result["price"],
                    "pets_allowed": result.get("pets_allowed"),
                    "document_name": result["document_name"],
                }
            return list(unique.values())

        unique = {}
        for chunk in self._documents.values():
            unique[chunk.property_id] = {
                "property_id": chunk.property_id,
                "property_name": chunk.property_name,
                "city": chunk.city,
                "property_type": chunk.property_type,
                "bedrooms": chunk.bedrooms,
                "bathrooms": chunk.bathrooms,
                "garages": chunk.garages,
                "price": chunk.price,
                "pets_allowed": chunk.pets_allowed,
                "document_name": chunk.document_name,
            }
        return list(unique.values())

    def _cosine_similarity(self, left: List[float], right: List[float]) -> float:
        if not left or not right:
            return 0.0
        length = min(len(left), len(right))
        numerator = sum(left[index] * right[index] for index in range(length))
        left_norm = math.sqrt(sum(value * value for value in left[:length])) or 1.0
        right_norm = math.sqrt(sum(value * value for value in right[:length])) or 1.0
        return numerator / (left_norm * right_norm)

    def _lexical_overlap(self, query: str, content: str) -> float:
        query_terms = {term.lower() for term in query.split() if term.strip()}
        content_terms = {term.lower().strip(".,:;!?()[]{}") for term in content.split() if term.strip()}
        if not query_terms:
            return 0.0
        return len(query_terms.intersection(content_terms)) / len(query_terms)

    def _matches_filters(self, chunk: DocumentChunk, filters: SearchFilters | None) -> bool:
        if not filters:
            return True
        if filters.min_bedrooms is not None and chunk.bedrooms < filters.min_bedrooms:
            return False
        if filters.max_price is not None and chunk.price > filters.max_price:
            return False
        if filters.min_price is not None and chunk.price < filters.min_price:
            return False
        if filters.pets_allowed is not None and chunk.pets_allowed is not filters.pets_allowed:
            return False
        return True

    def _build_azure_filter(self, filters: SearchFilters | None) -> str | None:
        if not filters:
            return None
        parts: List[str] = []
        if filters.min_bedrooms is not None:
            parts.append(f"bedrooms ge {filters.min_bedrooms}")
        if filters.max_price is not None:
            parts.append(f"price le {filters.max_price}")
        if filters.min_price is not None:
            parts.append(f"price ge {filters.min_price}")
        if filters.pets_allowed is not None:
            parts.append(f"pets_allowed eq {'true' if filters.pets_allowed else 'false'}")
        return " and ".join(parts) if parts else None
