"""Retrieve evidence, budget context, generate, and resolve source IDs."""
from pathlib import Path
import json
from .contracts import AnswerContractError, parse_model_answer
from .context import DEFAULT_PROMPT_PROFILE, PROMPT_PROFILES, build_messages, fits_context, prompt_token_upper_bound
from .errors import ContextBudgetError, InvalidModelOutput


class AnswerService:
    def __init__(self, retriever, client, *, num_ctx=4096, num_predict=384, prompt_profile=DEFAULT_PROMPT_PROFILE):
        if prompt_profile not in PROMPT_PROFILES:
            raise ValueError("Unknown prompt profile")
        self.prompt_profile = prompt_profile
        self.retriever, self.client = retriever, client
        self.num_ctx, self.num_predict = num_ctx, num_predict
        self.last_context_summary = {}
        self.last_generation_metrics = {}

    def ask(self, question):
        if not isinstance(question, str) or not question.strip() or len(question) > 1000:
            raise ValueError("Question must be nonblank text of at most 1000 characters")
        question = question.strip()
        self.last_context_summary = {}
        self.last_generation_metrics = {}
        hits = self.retriever.search(question, top_k=5)
        evidence, omitted = [], []
        usable_candidates = 0
        for hit in hits:
            p = hit["passage"]
            if not p["text"].strip():
                continue
            usable_candidates += 1
            if any(e["passage_id"] == p["id"] for e in evidence):
                continue
            entry = {"id": f"S{len(evidence)+1}", "passage_id": p["id"],
                     "text": p["text"], "headings": p["headings"], "release": p["release"],
                     "source_url": p["source_url"]}
            messages, _ = build_messages(question, evidence + [entry], prompt_profile=self.prompt_profile)
            if fits_context(messages, self.num_ctx, self.num_predict):
                evidence.append(entry)
            else:
                omitted.append(p["id"])
        self.last_context_summary = {"retrieved": len(hits), "included": len(evidence), "omitted_passage_ids": omitted}
        if not usable_candidates:
            return {"status": "insufficient_evidence", "answer": None, "citations": [], "evidence": [], "error": None}
        if not evidence:
            raise ContextBudgetError("Retrieved passages do not fit; no source text was silently truncated")
        messages, schema = build_messages(question, evidence, prompt_profile=self.prompt_profile)
        self.last_context_summary["prompt_token_upper_bound"] = prompt_token_upper_bound(messages)
        raw = self.client.generate(messages=messages, schema=schema)
        self.last_generation_metrics = dict(getattr(self.client, "last_metrics", {}))
        try:
            answer = parse_model_answer(raw, [e["id"] for e in evidence])
        except AnswerContractError as error:
            raise InvalidModelOutput("Model output failed answer/reference validation") from error
        by_id = {e["id"]: e for e in evidence}
        citations = [{"id": sid, "passage_id": by_id[sid]["passage_id"], "source_url": by_id[sid]["source_url"]}
                     for sid in answer.citation_ids]
        return {"status": answer.status, "answer": answer.answer, "citations": citations,
                "evidence": evidence, "error": None}


ANSWER_MODES = ("generative", "extractive-v1", "answerability-v1", "quote-gate-v1")


def load_answer_service(root, *, prompt_profile=DEFAULT_PROMPT_PROFILE, answer_mode="generative"):
    if answer_mode not in ANSWER_MODES:
        raise ValueError("Unknown answer mode")
    from ..retrieval.keyword import KeywordIndex
    from .client import OllamaClient
    root = Path(root)
    config = json.loads((root / "docs/models/generation-local.json").read_text(encoding="utf-8"))
    if answer_mode != "generative":
        from .extractive import ExtractiveAnswerService
        from .answerability import strategy_options
        strategy = {} if answer_mode == "extractive-v1" else strategy_options(answer_mode)
        return ExtractiveAnswerService(KeywordIndex.from_jsonl(root / "data/processed/flask-passages.jsonl"),
            OllamaClient(config), num_ctx=config["options"]["num_ctx"], num_predict=config["options"]["num_predict"], **strategy)
    return AnswerService(KeywordIndex.from_jsonl(root / "data/processed/flask-passages.jsonl"), OllamaClient(config),
                         num_ctx=config["options"]["num_ctx"], num_predict=config["options"]["num_predict"], prompt_profile=prompt_profile)
