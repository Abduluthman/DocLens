"""Passage retrieval evaluation, independent of answer generation."""


def evaluate(index, questions, top_k=5):
    if top_k < 1:
        raise ValueError("top_k must be positive")
    known = {p["id"] for p in index.passages}
    seen = set()
    rows = []
    for q in questions:
        if q["id"] in seen:
            raise ValueError("Duplicate question IDs")
        seen.add(q["id"])
        relevant = set(q["relevant_passage_ids"])
        if q["answerable"] and not relevant:
            raise ValueError(f"Missing relevance labels for {q['id']}")
        if not q["answerable"] and relevant:
            raise ValueError(f"Unanswerable question has relevance labels: {q['id']}")
        if relevant - known:
            raise ValueError(f"Stale passage labels for {q['id']}; review extraction and labels")
        results = index.search(q["question"], top_k)
        retrieved = [hit["passage"]["id"] for hit in results]
        ranks = [i + 1 for i, pid in enumerate(retrieved) if pid in relevant]
        rows.append({
            "id": q["id"], "question": q["question"], "answerable": q["answerable"],
            "first_relevant_rank": min(ranks) if ranks else None,
            "recall_at_k": len(relevant.intersection(retrieved)) / len(relevant) if relevant else None,
            "reciprocal_rank_at_k": 1 / min(ranks) if ranks else (0 if relevant else None),
            "results": [{"passage_id": hit["passage"]["id"], "score": hit["score"],
                         "source_url": hit["passage"]["source_url"],
                         "headings": hit["passage"]["headings"],
                         **({"component_ranks": hit["component_ranks"]} if "component_ranks" in hit else {})} for hit in results],
        })
    supported = [row for row in rows if row["answerable"]]
    return {
        "top_k": top_k, "answerable_count": len(supported),
        "unsupported_count": len(rows) - len(supported),
        "mean_recall_at_k": sum(row["recall_at_k"] for row in supported) / len(supported) if supported else None,
        "mrr_at_k": sum(row["reciprocal_rank_at_k"] for row in supported) / len(supported) if supported else None,
        "unsupported_with_results": sum(bool(row["results"]) for row in rows if not row["answerable"]),
        "questions": rows,
    }
