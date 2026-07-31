import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from app.retrieval import HybridRetriever


DATASET = Path(__file__).parents[1] / "evals" / "dataset.jsonl"


def run() -> dict[str, float | int]:
    cases = [
        json.loads(line)
        for line in DATASET.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    reciprocal_ranks: list[float] = []
    hit_at_3 = 0

    for case in cases:
        retriever = HybridRetriever()
        for document in case["documents"]:
            retriever.add_document(document["id"], document["title"], document["text"])
        results = retriever.search(case["question"], top_k=3)
        ranked_ids = [result.chunk.document_id for result in results]
        expected = case["relevant_document_id"]
        if expected in ranked_ids:
            rank = ranked_ids.index(expected) + 1
            reciprocal_ranks.append(1 / rank)
            hit_at_3 += 1
        else:
            reciprocal_ranks.append(0.0)

    return {
        "cases": len(cases),
        "hit_rate_at_3": round(hit_at_3 / len(cases), 3),
        "mrr": round(sum(reciprocal_ranks) / len(cases), 3),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
