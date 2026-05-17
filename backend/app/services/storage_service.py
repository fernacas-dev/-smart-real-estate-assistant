from __future__ import annotations

from pathlib import Path
from typing import List

try:
    from azure.storage.blob import BlobServiceClient
except ModuleNotFoundError:  # pragma: no cover
    BlobServiceClient = None

from app.core.config import Settings


class StorageService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = None
        if BlobServiceClient and not settings.use_mock_services and settings.azure_storage_configured:
            self.client = BlobServiceClient.from_connection_string(settings.azure_storage_connection_string)

    def upload_documents_to_blob(self, documents: List[Path]) -> int:
        if not self.client:
            return len(documents)

        container_client = self.client.get_container_client(self.settings.azure_storage_container_name)
        if not container_client.exists():
            container_client.create_container()

        for document in documents:
            container_client.upload_blob(name=document.name, data=document.read_bytes(), overwrite=True)
        return len(documents)

    def list_documents(self) -> List[str]:
        if not self.client:
            return []
        container_client = self.client.get_container_client(self.settings.azure_storage_container_name)
        return [blob.name for blob in container_client.list_blobs()]
