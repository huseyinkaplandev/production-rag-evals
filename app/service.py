from app.models import Citation, QueryOut
from app.retrieval import HybridRetriever, SearchResult, tokenize


class RagService:
    def __init__(self) -> None:
        self.retriever = HybridRetriever()

    def ingest(self, document_id: str, title: str, text: str) -> int:
        return self.retriever.add_document(document_id, title, text)

    @staticmethod
    def _is_grounded(question: str, result: SearchResult | None) -> bool:
        if result is None:
            return False
        query_terms = set(tokenize(question))
        result_terms = set(tokenize(result.chunk.text))
        return len(query_terms & result_terms) >= min(2, len(query_terms))

    def answer(self, question: str, top_k: int) -> QueryOut:
        results = self.retriever.search(question, top_k=top_k)
        top = results[0] if results else None
        grounded = self._is_grounded(question, top)

        if not grounded:
            answer = "I do not have enough grounded context to answer."
        else:
            answer = top.chunk.text

        citations = [
            Citation(
                document_id=result.chunk.document_id,
                title=result.chunk.title,
                chunk_id=result.chunk.chunk_id,
                score=result.score,
                excerpt=result.chunk.text[:260],
            )
            for result in results
        ]
        return QueryOut(answer=answer, citations=citations, grounded=grounded)

