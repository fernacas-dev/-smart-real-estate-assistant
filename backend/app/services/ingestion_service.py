from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List
from uuid import uuid4

from app.core.config import Settings
from app.domain.models import DocumentChunk, PropertyDocument
from app.services.openai_service import OpenAIService
from app.services.search_service import SearchService
from app.services.storage_service import StorageService


class IngestionService:
    def __init__(
        self,
        settings: Settings,
        openai_service: OpenAIService,
        search_service: SearchService,
        storage_service: StorageService,
    ) -> None:
        self.settings = settings
        self.openai_service = openai_service
        self.search_service = search_service
        self.storage_service = storage_service
        self.sample_dir = Path(__file__).resolve().parents[1] / "data" / "sample_documents"
        self.uploaded_dir = Path(__file__).resolve().parents[1] / "data" / "uploaded_documents"
        self.uploaded_dir.mkdir(parents=True, exist_ok=True)

    def load_sample_documents(self) -> List[Path]:
        sample_docs = sorted(self.sample_dir.glob("*.md"))
        uploaded_docs = sorted(self.uploaded_dir.glob("*.md"))
        return sample_docs + uploaded_docs

    def save_uploaded_documents(self, files: List[tuple[str, bytes]]) -> List[Path]:
        saved: List[Path] = []
        for filename, content in files:
            safe_name = Path(filename).name
            target = self.uploaded_dir / safe_name
            target.write_bytes(content)
            saved.append(target)
        self.storage_service.upload_documents_to_blob(saved)
        return saved

    def parse_documents(self, documents: List[Path]) -> List[PropertyDocument]:
        parsed: List[PropertyDocument] = []
        for document in documents:
            text = document.read_text(encoding="utf-8")
            sections = self._parse_markdown_sections(text)
            title = self._extract_title(text)
            property_id = document.stem
            features = self._extract_bullets(sections.get("Features", ""))
            amenities = self._extract_bullets(sections.get("Amenities", ""))
            rules = self._extract_bullets(sections.get("Rules", ""))
            location = sections.get("Location", "").strip()
            notes = sections.get("Additional Notes", "").strip()
            price = self._extract_price(sections.get("Price", ""))
            pets_allowed = self._infer_pets_allowed(" ".join([sections.get("Amenities", ""), sections.get("Rules", ""), notes]))
            bedrooms = self._extract_number(features, "bedrooms")
            bathrooms = self._extract_number(features, "bathrooms")
            garages = self._extract_number(features, "garage")
            property_type = "house" if "house" in title.lower() else "apartment" if "apartment" in title.lower() else "studio" if "studio" in title.lower() else "loft"

            parsed.append(
                PropertyDocument(
                    property_id=property_id,
                    property_name=title,
                    document_name=document.name,
                    description=sections.get("Description", "").strip(),
                    features=features,
                    amenities=amenities,
                    rules=rules,
                    location=location,
                    price_brl=price,
                    bedrooms=bedrooms,
                    bathrooms=bathrooms,
                    garages=garages,
                    property_type=property_type,
                    pets_allowed=pets_allowed,
                    additional_notes=notes,
                )
            )
        return parsed

    def chunk_documents(self, properties: List[PropertyDocument]) -> List[DocumentChunk]:
        chunks: List[DocumentChunk] = []
        for property_doc in properties:
            sections = {
                "Description": property_doc.description,
                "Features": "\n".join(property_doc.features),
                "Amenities": "\n".join(property_doc.amenities),
                "Rules": "\n".join(property_doc.rules),
                "Location": property_doc.location,
                "Price": f"BRL {property_doc.price_brl:,.0f}",
                "Additional Notes": property_doc.additional_notes,
            }
            for section, content in sections.items():
                for chunk_text in self._split_text(content):
                    chunk = DocumentChunk(
                        id=str(uuid4()),
                        property_id=property_doc.property_id,
                        property_name=property_doc.property_name,
                        document_name=property_doc.document_name,
                        content=f"{property_doc.property_name}\n{section}\n{chunk_text}",
                        page_number=1,
                        section=section,
                        city=property_doc.city,
                        property_type=property_doc.property_type,
                        amenities=property_doc.amenities,
                        pets_allowed=property_doc.pets_allowed,
                        bedrooms=property_doc.bedrooms,
                        bathrooms=property_doc.bathrooms,
                        garages=property_doc.garages,
                        price=property_doc.price_brl,
                        updated_at=datetime.now(timezone.utc).isoformat(),
                    )
                    chunk.content_vector = self.openai_service.generate_embeddings(chunk.content)
                    chunks.append(chunk)
        return chunks

    def enrich_metadata(self, chunks: List[DocumentChunk]) -> List[DocumentChunk]:
        return chunks

    def ingest(self) -> Dict[str, int]:
        documents = self.load_sample_documents()
        self.storage_service.upload_documents_to_blob(documents)
        parsed = self.parse_documents(documents)
        chunks = self.enrich_metadata(self.chunk_documents(parsed))
        vector_dimensions = len(chunks[0].content_vector) if chunks else 64
        self.search_service.create_index_if_not_exists(vector_dimensions=vector_dimensions)
        indexed = self.search_service.upload_documents(chunks)
        return {
            "documents_processed": len(documents),
            "chunks_created": len(chunks),
            "indexed": indexed,
        }

    def _parse_markdown_sections(self, text: str) -> Dict[str, str]:
        pattern = re.compile(r"^##\s+(.*?)\n(.*?)(?=^##\s+|\Z)", re.MULTILINE | re.DOTALL)
        return {match.group(1).strip(): match.group(2).strip() for match in pattern.finditer(text)}

    def _extract_title(self, text: str) -> str:
        first_line = text.splitlines()[0]
        return first_line.replace("#", "").strip()

    def _extract_bullets(self, section: str) -> List[str]:
        return [line.replace("- ", "").strip() for line in section.splitlines() if line.strip().startswith("- ")]

    def _extract_price(self, text: str) -> float:
        match = re.search(r"([\d\.,]+)", text.replace(",", ""))
        return float(match.group(1)) if match else 0.0

    def _extract_number(self, items: List[str], keyword: str) -> int:
        for item in items:
            if keyword in item.lower():
                match = re.search(r"(\d+)", item)
                if match:
                    return int(match.group(1))
        return 0

    def _infer_pets_allowed(self, text: str) -> bool | None:
        lower = text.lower()
        if "pets are allowed" in lower or "pets are welcome" in lower or "permit cats and dogs" in lower:
            return True
        if "pets are not allowed" in lower or "pets not allowed" in lower:
            return False
        return None

    def _split_text(self, text: str) -> List[str]:
        if len(text) <= self.settings.chunk_size:
            return [text]

        chunks: List[str] = []
        start = 0
        while start < len(text):
            end = min(start + self.settings.chunk_size, len(text))
            chunks.append(text[start:end].strip())
            if end >= len(text):
                break
            start = max(0, end - self.settings.chunk_overlap)
        return chunks
