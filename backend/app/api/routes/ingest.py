from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.dependencies import get_ingestion_service
from app.domain.schemas import IngestResponse, UploadDocumentsResponse
from app.services.ingestion_service import IngestionService

router = APIRouter(tags=["ingestion"])


@router.post("/ingest", response_model=IngestResponse)
def ingest_documents(ingestion_service: IngestionService = Depends(get_ingestion_service)) -> IngestResponse:
    return IngestResponse(**ingestion_service.ingest())


@router.post("/ingest/upload", response_model=UploadDocumentsResponse)
async def upload_documents(
    files: list[UploadFile] = File(...),
    ingestion_service: IngestionService = Depends(get_ingestion_service),
) -> UploadDocumentsResponse:
    markdown_files: list[tuple[str, bytes]] = []
    for file in files:
        if not file.filename or not file.filename.lower().endswith(".md"):
            raise HTTPException(status_code=400, detail="Only Markdown (.md) documents are supported.")
        markdown_files.append((file.filename, await file.read()))

    saved = ingestion_service.save_uploaded_documents(markdown_files)
    return UploadDocumentsResponse(uploaded=len(saved), filenames=[path.name for path in saved])
