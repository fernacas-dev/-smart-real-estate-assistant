from __future__ import annotations

import re
from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, List, Tuple

from app.core.config import Settings
from app.domain.models import RagAnswer, SearchFilters, SourceAttribution
from app.services.openai_service import OpenAIService
from app.services.search_service import SearchService
from app.services.session_service import SessionService


class RagService:
    def __init__(
        self,
        settings: Settings,
        openai_service: OpenAIService,
        search_service: SearchService,
        session_service: SessionService,
    ) -> None:
        self.settings = settings
        self.openai_service = openai_service
        self.search_service = search_service
        self.session_service = session_service

    def answer_question(self, question: str, session_id: str | None = None) -> RagAnswer:
        filters = self._extract_filters(question)
        query_vector = self.openai_service.generate_embeddings(question)
        chunks = self.search_service.search_relevant_chunks(
            query=question,
            query_vector=query_vector,
            top_k=self.settings.retrieval_top_k,
            filters=filters,
        )

        if not chunks:
            return RagAnswer(
                answer="The available property documents do not provide enough evidence to answer that question.",
                sources=[],
                confidence="low",
                matched_properties=[],
                retrieved_chunks=0,
                generated_at=datetime.now(timezone.utc),
            )

        grouped: Dict[str, List[str]] = defaultdict(list)
        sources: List[SourceAttribution] = []
        for chunk in chunks:
            grouped[chunk.property_name].append(f"{chunk.section}: {chunk.content}")
            sources.append(
                SourceAttribution(
                    document=chunk.document_name,
                    section=chunk.section,
                    snippet=self._truncate(chunk.content.replace(f"{chunk.property_name}\n{chunk.section}\n", "")),
                    property_name=chunk.property_name,
                )
            )

        conversation_history = self._format_history(session_id) if session_id else ""
        answer = self._build_grounded_answer(
            question=question,
            grouped_context=grouped,
            sources=sources,
            conversation_history=conversation_history,
        )
        confidence = "high" if len(chunks) >= 3 else "medium"
        matched_properties = list(dict.fromkeys(chunk.property_name for chunk in chunks))

        return RagAnswer(
            answer=answer,
            sources=sources,
            confidence=confidence,
            matched_properties=matched_properties,
            retrieved_chunks=len(chunks),
            generated_at=datetime.now(timezone.utc),
        )

    def _build_grounded_answer(
        self,
        question: str,
        grouped_context: Dict[str, List[str]],
        sources: List[SourceAttribution],
        conversation_history: str,
    ) -> str:
        comparative_answer = self._build_comparative_answer(question, grouped_context, sources)
        if comparative_answer:
            return comparative_answer

        matches = self._heuristic_filter(question, grouped_context)
        if matches:
            answer_body = "; ".join(matches)
            citations = ", ".join(f"[{source.property_name} - {source.section}]" for source in sources[: min(3, len(sources))])
            return f"{answer_body}. Citations: {citations}"

        context = "\n\n".join(
            f"{property_name}\n" + "\n".join(items)
            for property_name, items in grouped_context.items()
        )
        completion = self.openai_service.generate_chat_completion(
            question=question,
            context=context,
            conversation_history=conversation_history,
        )
        cleaned = completion.strip()
        if "citations:" not in cleaned.lower():
            citations = ", ".join(f"[{source.property_name} - {source.section}]" for source in sources[: min(3, len(sources))])
            cleaned = f"{cleaned} Citations: {citations}".strip()
        return cleaned

    def _heuristic_filter(self, question: str, grouped_context: Dict[str, List[str]]) -> List[str]:
        desired_terms = self._normalize_terms(question)
        explicit_matches: List[Tuple[str, str]] = []
        for property_name, content_parts in grouped_context.items():
            text = " ".join(content_parts).lower()
            if all(term in text for term in desired_terms):
                explicit_matches.append((property_name, text))

        results = []
        for property_name, text in explicit_matches:
            summary_bits = []
            if "balcony" in text:
                summary_bits.append("includes a balcony")
            if "pets are allowed" in text or "pets are welcome" in text or "permit cats and dogs" in text:
                summary_bits.append("allows pets")
            if "swimming pool" in text:
                summary_bits.append("has a swimming pool")
            if "wi-fi" in text:
                summary_bits.append("includes Wi-Fi")
            if "near public transportation" in text:
                summary_bits.append("is near public transportation")
            if "2 garage spaces" in text:
                summary_bits.append("offers two garage spaces")
            if not summary_bits:
                summary_bits.append("matches the requested criteria based on the indexed documents")
            results.append(f"{property_name} {' and '.join(summary_bits)}")
        return results

    def _normalize_terms(self, question: str) -> List[str]:
        lower = question.lower()
        mapping = {
            "balcony": ["balcony"],
            "pets": ["pets"],
            "pet": ["pets"],
            "pool": ["swimming pool"],
            "garden": ["garden"],
            "wifi": ["wi-fi"],
            "wi-fi": ["wi-fi"],
            "garage": ["garage"],
            "transportation": ["public transportation"],
        }
        terms = []
        for raw, normalized in mapping.items():
            if raw in lower:
                terms.extend(normalized)
        bedrooms_match = re.search(r"(\d+)\s+bedroom", lower)
        if bedrooms_match:
            terms.append(f"{bedrooms_match.group(1)} bedroom")
        return terms

    def _truncate(self, text: str, max_length: int = 180) -> str:
        if len(text) <= max_length:
            return text
        return text[: max_length - 3].rstrip() + "..."

    def _format_history(self, session_id: str) -> str:
        turns = self.session_service.get_history(session_id)
        if not turns:
            return ""
        return "\n".join(f"{turn.role.title()}: {turn.message}" for turn in turns)

    def _build_comparative_answer(
        self,
        question: str,
        grouped_context: Dict[str, List[str]],
        sources: List[SourceAttribution],
    ) -> str | None:
        lower = question.lower()
        if "cheapest" not in lower and "most affordable" not in lower and "lowest price" not in lower:
            return None

        prices: List[tuple[str, float]] = []
        for property_name, content_parts in grouped_context.items():
            joined = " ".join(content_parts)
            price_match = re.search(r"BRL\s*([\d,]+)", joined, re.IGNORECASE)
            if price_match:
                prices.append((property_name, float(price_match.group(1).replace(",", ""))))

        if not prices:
            return None

        cheapest_name, cheapest_price = sorted(prices, key=lambda item: item[1])[0]
        citations = ", ".join(
            f"[{source.property_name} - {source.section}]"
            for source in sources
            if source.property_name == cheapest_name
        )
        return f"{cheapest_name} is the most affordable option in the retrieved evidence at BRL {cheapest_price:,.0f}. Citations: {citations or '[]'}"

    def _extract_filters(self, question: str) -> SearchFilters:
        lower = question.lower()
        filters = SearchFilters()

        more_than_bedrooms = re.search(r"(?:more than|at least|min(?:imum)?)(?:\s+of)?\s+(\d+)\s+bed", lower)
        exact_bedrooms = re.search(r"(\d+)\s+bed(?:room)?s?", lower)
        if more_than_bedrooms:
            filters.min_bedrooms = int(more_than_bedrooms.group(1)) + (1 if "more than" in more_than_bedrooms.group(0) else 0)
        elif exact_bedrooms:
            filters.min_bedrooms = int(exact_bedrooms.group(1))

        if "allow pets" in lower or "pet-friendly" in lower or "pets allowed" in lower:
            filters.pets_allowed = True
        elif "pets not allowed" in lower or "no pets" in lower or "without pets" in lower:
            filters.pets_allowed = False

        max_price_match = re.search(r"(?:under|below|less than|max(?:imum)?|up to)\s*(?:brl|r\$)?\s*([\d\.,]+)", lower)
        min_price_match = re.search(r"(?:over|above|more than|min(?:imum)?)(?:\s+brl|\s+r\$)?\s*([\d\.,]+)", lower)
        if max_price_match:
            filters.max_price = self._parse_price(max_price_match.group(1))
        if min_price_match and ("bed" not in min_price_match.group(0)):
            filters.min_price = self._parse_price(min_price_match.group(1))
        return filters

    def _parse_price(self, raw_value: str) -> float:
        cleaned = raw_value.replace(".", "").replace(",", "")
        return float(cleaned)
