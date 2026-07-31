from app.retrieval import HybridRetriever, chunk_text


def test_chunking_uses_overlap() -> None:
    words = [f"word{i}" for i in range(120)]
    chunks = chunk_text(" ".join(words), max_words=50, overlap=10)
    assert len(chunks) == 3
    assert chunks[0].split()[-10:] == chunks[1].split()[:10]


def test_hybrid_retrieval_returns_relevant_document_first() -> None:
    retriever = HybridRetriever()
    retriever.add_document("billing", "Billing", "Refunds are available within fourteen days.")
    retriever.add_document("security", "Security", "Encryption is required on managed laptops.")
    results = retriever.search("What is the refund window?", top_k=2)
    assert results[0].chunk.document_id == "billing"


def test_reingest_replaces_existing_document() -> None:
    retriever = HybridRetriever()
    retriever.add_document("policy", "Old", "Old text")
    retriever.add_document("policy", "New", "New text")
    result = retriever.search("New", top_k=1)[0]
    assert result.chunk.title == "New"

