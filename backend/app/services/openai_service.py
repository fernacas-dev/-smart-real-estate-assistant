from __future__ import annotations

import math
from hashlib import sha256
from typing import List

try:
    from openai import AzureOpenAI
except ModuleNotFoundError:  # pragma: no cover
    AzureOpenAI = None

from app.core.config import Settings
from app.core.prompts import SYSTEM_PROMPT


class OpenAIService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = None
        if AzureOpenAI and not settings.use_mock_services and settings.azure_openai_configured:
            self.client = AzureOpenAI(
                api_key=settings.azure_openai_api_key,
                azure_endpoint=settings.azure_openai_endpoint,
                api_version=settings.azure_openai_api_version,
            )

    def generate_embeddings(self, text: str) -> List[float]:
        if self.client:
            response = self.client.embeddings.create(
                model=self.settings.azure_openai_embedding_deployment,
                input=text,
            )
            return list(response.data[0].embedding)
        return self._mock_embedding(text)

    def generate_chat_completion(self, question: str, context: str, conversation_history: str = "") -> str:
        if self.client:
            response = self.client.chat.completions.create(
                model=self.settings.azure_openai_deployment,
                temperature=0.1,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"Conversation history:\n{conversation_history or 'No prior turns.'}\n\nContext:\n{context}\n\nQuestion:\n{question}",
                    },
                ],
            )
            return response.choices[0].message.content or ""
        return self._mock_answer(question=question, context=context, conversation_history=conversation_history)

    def _mock_embedding(self, text: str, dimensions: int = 64) -> List[float]:
        values = [0.0] * dimensions
        tokens = [token.strip(".,:;!?()[]{}").lower() for token in text.split() if token.strip()]
        if not tokens:
            return values

        for token in tokens:
            digest = sha256(token.encode("utf-8")).digest()
            for index in range(dimensions):
                values[index] += digest[index % len(digest)] / 255.0

        norm = math.sqrt(sum(value * value for value in values)) or 1.0
        return [value / norm for value in values]

    def _mock_answer(self, question: str, context: str, conversation_history: str = "") -> str:
        if "not enough evidence" in context.lower():
            return "The available documents do not provide enough evidence to answer that question. Citations: []"
        if conversation_history:
            return f"Using the indexed property documents and prior conversation context, here is the grounded answer:\n{context}"
        return f"Based on the indexed property documents, here is the grounded answer:\n{context}"
