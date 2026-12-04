"""Validate evaluation evidence and split integrity without running search."""
import hashlib
import json
from pathlib import Path


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def validate_dataset(directory, passage_path):
    directory, passage_path = Path(directory), Path(passage_path)
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    if hashlib.sha256(passage_path.read_bytes()).hexdigest() != manifest["passages_sha256"]:
        raise ValueError("Passage snapshot changed; review evidence labels")
    passages = {p["id"]: p for p in read_jsonl(passage_path)}
    ids, texts, support_sets, summary = set(), set(), {}, {}
    for split in ("tuning", "held_out"):
        filename = f"{split}.jsonl"
        path = directory / filename
        if hashlib.sha256(path.read_bytes()).hexdigest() != manifest["files"][filename]:
            raise ValueError(f"Dataset checksum mismatch: {filename}")
        questions = read_jsonl(path)
        if not questions:
            raise ValueError(f"Empty split: {split}")
        support_sets[split] = set()
        for q in questions:
            normalized = " ".join(q["question"].lower().split())
            if not normalized or q["id"] in ids or normalized in texts:
                raise ValueError("Empty or duplicate question / ID across splits")
            ids.add(q["id"])
            texts.add(normalized)
            if q["split"] != split or type(q["answerable"]) is not bool:
                raise ValueError("Invalid split or answerability flag")
            relevant = q["relevant_passage_ids"]
            if len(set(relevant)) != len(relevant):
                raise ValueError("Duplicate relevance label")
            if q["answerable"]:
                if not relevant or not q["reference_answer"]:
                    raise ValueError("Supported question needs answer and evidence")
                if set(relevant) - passages.keys():
                    raise ValueError("Stale passage label")
                if q["source_urls"] != [passages[pid]["source_url"] for pid in relevant]:
                    raise ValueError("Evidence source URL mismatch")
                if [e["passage_id"] for e in q["evidence"]] != relevant:
                    raise ValueError("Evidence anchors must match every relevance label")
                for evidence in q["evidence"]:
                    anchor = " ".join(evidence["anchor"].split())
                    body = " ".join(passages[evidence["passage_id"]]["text"].split())
                    if not anchor or anchor not in body:
                        raise ValueError("Evidence anchor missing from source passage")
                support_sets[split].update(relevant)
            elif relevant or q["source_urls"] or q["evidence"] or q["reference_answer"] is not None:
                raise ValueError("Unsupported question must not have answer or support labels")
            if not q["review_note"]:
                raise ValueError("Missing review note")
        summary[split] = {"count": len(questions), "supported": sum(q["answerable"] for q in questions)}
    if support_sets["tuning"] & support_sets["held_out"]:
        raise ValueError("Labeled support passages overlap across splits")
    return summary
