from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.models import DocumentIn, QueryIn, QueryOut
from app.seed import SEED_DOCUMENTS, seed
from app.service import RagService

app = FastAPI(
    title="Production RAG & Evals Reference",
    version="0.1.0",
    description="Hybrid retrieval, grounded answers, citations, and offline evaluation.",
)
service = RagService()
seed(service)


@app.get("/", include_in_schema=False)
def demo() -> FileResponse:
    return FileResponse(Path(__file__).parents[1] / "demo" / "index.html")


@app.get("/og.jpg", include_in_schema=False)
def og_image() -> FileResponse:
    return FileResponse(Path(__file__).parents[1] / "demo" / "og.jpg", media_type="image/jpeg")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/corpus")
def corpus() -> dict[str, list[dict[str, str]]]:
    """What the hosted demo is allowed to answer from."""
    return {"documents": SEED_DOCUMENTS}


@app.post("/documents", status_code=201)
def ingest(document: DocumentIn) -> dict[str, int | str]:
    chunk_count = service.ingest(document.id, document.title, document.text)
    return {"document_id": document.id, "chunks": chunk_count}


@app.post("/query", response_model=QueryOut)
def query(payload: QueryIn) -> QueryOut:
    return service.answer(payload.question, payload.top_k)

