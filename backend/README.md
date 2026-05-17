# Backend Notes

The backend is documented from the repository root. Start the API with:

```bash
uvicorn app.main:app --reload
```

When `USE_MOCK_SERVICES=true`, the application uses local embeddings and an in-memory search store so the MVP works without Azure credentials.
