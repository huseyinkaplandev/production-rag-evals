from pydantic import BaseModel, Field


class DocumentIn(BaseModel):
    id: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=1, max_length=240)
    text: str = Field(min_length=1, max_length=50_000)


class QueryIn(BaseModel):
    question: str = Field(min_length=2, max_length=1_000)
    top_k: int = Field(default=3, ge=1, le=10)


class Citation(BaseModel):
    document_id: str
    title: str
    chunk_id: str
    score: float
    excerpt: str


class QueryOut(BaseModel):
    answer: str
    citations: list[Citation]
    grounded: bool

