from uuid import uuid4

from fastapi import APIRouter, Depends

from app.dependencies import get_rag_service, get_session_service
from app.domain.schemas import ChatRequest, ChatResponse, SourceResponse
from app.services.rag_service import RagService
from app.services.session_service import SessionService

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    rag_service: RagService = Depends(get_rag_service),
    session_service: SessionService = Depends(get_session_service),
) -> ChatResponse:
    session_id = request.session_id or str(uuid4())
    result = rag_service.answer_question(request.message, session_id=session_id)
    session_service.append_turn(session_id=session_id, role="user", message=request.message)
    session_service.append_turn(session_id=session_id, role="assistant", message=result.answer)
    return ChatResponse(
        answer=result.answer,
        sources=[SourceResponse(**source.__dict__) for source in result.sources],
        confidence=result.confidence,
        matched_properties=result.matched_properties,
        retrieved_chunks=result.retrieved_chunks,
        session_id=session_id,
        generated_at=result.generated_at,
    )
