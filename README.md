# Smart Real Estate Assistant

Smart Real Estate Assistant is a portfolio-ready Retrieval-Augmented Generation (RAG) chatbot for real estate use cases. It combines a FastAPI backend, a React + TypeScript frontend, Azure OpenAI embeddings and chat generation, Azure AI Search vector retrieval, and Azure Blob Storage for document handling. The repository also supports a `USE_MOCK_SERVICES=true` mode so the MVP can run locally without cloud credentials.

## Project Overview

The application answers natural language questions about five fictional properties in Curitiba, Brazil. Answers are grounded only in indexed property documents and include visible source citations for transparency.

Core capabilities:

- Document ingestion and reindexing
- Vector-ready chunking pipeline
- Azure-first service wrappers with local fallback mode
- REST API for health, properties, ingestion, and chat
- Session-based conversation continuity in the backend
- Responsive React chat interface with citations and status sidebar
- Docker-ready local packaging

## Architecture

### Backend

- `backend/app/api/routes`: REST endpoints
- `backend/app/core`: configuration, prompts, logging
- `backend/app/domain`: data models and API schemas
- `backend/app/services`: OpenAI, Search, Storage, ingestion, and RAG orchestration
- `backend/app/data/sample_documents`: fictional property markdown sources

### Frontend

- `frontend/src/components`: chat UI, citations, sidebar, loader
- `frontend/src/pages`: page composition
- `frontend/src/services`: API client
- `frontend/src/types`: shared TypeScript contracts

### RAG Flow

`Markdown documents -> parsing -> chunking -> embeddings -> vector index -> retrieval -> grounded answer -> source citations`

## Prerequisites

- Python 3.12+
- Node.js 20+
- npm 10+
- Azure OpenAI resource
- Azure AI Search resource
- Azure Blob Storage account

You can also run the MVP locally in mock mode without Azure credentials.

## Environment Variables

Copy [backend/.env.example](/d:/Work/Porfolio/project-1/backend/.env.example) to `backend/.env` and fill in the values you need.

```env
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_API_KEY=
AZURE_OPENAI_DEPLOYMENT=
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=
AZURE_OPENAI_API_VERSION=2024-10-21
AZURE_SEARCH_ENDPOINT=
AZURE_SEARCH_API_KEY=
AZURE_SEARCH_INDEX_NAME=real-estate-rag-index
AZURE_STORAGE_CONNECTION_STRING=
AZURE_STORAGE_CONTAINER_NAME=documents
BACKEND_CORS_ORIGINS=http://localhost:5173
USE_MOCK_SERVICES=true
```

Notes:

- Set `USE_MOCK_SERVICES=false` to use Azure services.
- In mock mode, embeddings and retrieval run locally so the demo remains functional.

## Backend Installation

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Run the API:

```bash
uvicorn app.main:app --reload
```

The API starts on `http://localhost:8000` and auto-ingests the sample documents during startup.

## Frontend Installation

```bash
cd frontend
npm install
npm run dev
```

The frontend runs on `http://localhost:5173`.

## Local Execution Steps

1. Create `backend/.env` from the example file.
2. Leave `USE_MOCK_SERVICES=true` for a local demo, or configure Azure credentials and set it to `false`.
3. Start the backend with `uvicorn app.main:app --reload`.
4. Start the frontend with `npm run dev`.
5. Open `http://localhost:5173`.

## Docker Execution

You can run the full stack with Docker Compose:

```bash
docker compose up --build
```

This exposes:

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`

## API Endpoints

- `GET /api/health`: reports service status and Azure configuration state
- `GET /api/properties`: lists indexed properties
- `POST /api/ingest`: rebuilds the document index
- `POST /api/ingest/upload`: uploads one or more Markdown property documents
- `POST /api/chat`: answers grounded questions with citations

Example chat request:

```json
{
  "message": "Which apartments in Curitiba have a balcony and allow pets?"
}
```

## Ingestion Workflow

1. The backend loads the five markdown files in `backend/app/data/sample_documents`.
2. Each file is parsed into structured property metadata.
3. Sections are chunked into retrieval-friendly text blocks.
4. Embeddings are generated through Azure OpenAI or the local mock embedder.
5. Chunks are uploaded to Azure AI Search or the in-memory mock index.
6. Documents can also be uploaded to Azure Blob Storage when configured.
7. Chat sessions reuse a rolling in-memory history so follow-up questions can stay contextual.
8. Session turns are also persisted to `backend/app/data/sessions/session_store.json` for local continuity across restarts.

## Supported Query Filters

The assistant now applies lightweight structured filtering before ranking chunks when questions mention:

- Bedroom minimums such as `3 bedrooms`, `at least 2 bedrooms`, or `more than 2 bedrooms`
- Price caps such as `under BRL 500000`, `below 700000`, or `up to 450000`
- Price floors such as `above BRL 300000`
- Pet constraints such as `allow pets`, `pet-friendly`, `no pets`, or `pets not allowed`

This improves retrieval precision for commercial search scenarios.

## Manual Test Checklist

Run these manual checks after starting backend and frontend:

1. Health and startup
   Confirm `GET /api/health` returns `status: ok` and the sidebar shows system status.
2. Default portfolio load
   Open the app and verify the sidebar lists the five Curitiba sample properties.
3. Basic grounded answer
   Ask: `Which apartments in Curitiba have a balcony and allow pets?`
   Expected: Downtown Curitiba Apartment appears in the answer with at least one citation.
4. Bedroom filter
   Ask: `Which properties have at least 3 bedrooms?`
   Expected: only relevant larger properties are mentioned.
5. Price filter
   Ask: `Which properties cost under BRL 500000?`
   Expected: lower-priced properties are mentioned and higher-priced ones are excluded.
6. Pets filter
   Ask: `Which properties allow pets?`
   Expected: pet-friendly properties appear, and pet-restricted ones do not.
7. Cheapest comparison
   Ask: `Which one is the cheapest?`
   Expected: the response identifies the lowest-priced retrieved property and cites price evidence.
8. Follow-up conversation
   Ask: `Which property includes Wi-Fi?` and then `And which one is the cheapest?`
   Expected: the same session continues and the second answer still works as a follow-up.
9. Upload flow
   Use the sidebar upload control to upload a new `.md` property document.
   Expected: upload succeeds, reindex runs, and the new property appears in the indexed property list.
10. Uploaded document retrieval
    Ask a question that only the uploaded property can answer.
    Expected: the chatbot cites the uploaded document.
11. Reindex button
    Click `Rebuild search index`.
    Expected: the UI stays responsive and properties remain queryable afterward.
12. Invalid upload
    Try uploading a non-Markdown file.
    Expected: the backend rejects it and the UI shows a failure message.
13. Backend restart continuity
    Restart the backend and continue using the same browser session.
    Expected: new follow-up calls still send the same `session_id`, and session persistence file exists locally.

## Example Questions

- Which apartments in Curitiba have a balcony and allow pets?
- Which property is the most affordable?
- Do any properties include a swimming pool?
- Which listing is best for a family that needs four bedrooms?
- Which property mentions Wi-Fi?
- Are there any pet restrictions in the indexed properties?

## Testing

Run backend tests with:

```bash
cd backend
pytest
```

The included tests cover ingestion and grounded chat responses in mock mode.

## Portfolio Highlights

- Clean modular architecture
- Azure-ready RAG integration points
- Citation-first answer design
- Commercially relevant domain use case
- Strong local demo path for screenshots and interviews

## Future Enhancements

- Persist session history in Redis or PostgreSQL
- Add document upload from the UI
- Support PDF ingestion with page-level citations
- Add authentication and role-based access control
- Include hybrid scoring analytics and feedback loops
- Add deployment IaC and production container orchestration for Azure hosting
