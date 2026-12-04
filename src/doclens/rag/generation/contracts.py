"""Provider-independent answer contract; no model calls or Flask imports."""
from copy import deepcopy
from dataclasses import dataclass
import json
import re
from typing import Any, Literal, Mapping, Protocol, Sequence

MAX_ANSWER_CHARS = 1600
MAX_MODEL_RESPONSE_BYTES = 16384
MODEL_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["answered", "insufficient_evidence"]},
        "answer": {"type": ["string", "null"], "maxLength": MAX_ANSWER_CHARS},
        "citation_ids": {"type": "array", "items": {"type": "string", "pattern": "^S[1-5]$"},
                         "uniqueItems": True, "maxItems": 5},
    },
    "required": ["status", "answer", "citation_ids"],
    "additionalProperties": False,
}


class AnswerContractError(ValueError):
    """Invalid model output; this is not an insufficient-evidence decision."""


@dataclass(frozen=True)
class ModelAnswer:
    status: Literal["answered", "insufficient_evidence"]
    answer: str | None
    citation_ids: tuple[str, ...]


class GenerationClient(Protocol):
    def generate(self, *, messages: Sequence[Mapping[str, str]], schema: Mapping[str, Any]) -> str:
        """Return raw final-answer JSON; operational failures raise separately."""
        ...


def _reference_ids(values):
    ids = set(values)
    if any(not isinstance(value, str) or re.fullmatch(r"S[1-5]", value) is None for value in ids):
        raise AnswerContractError("Evidence IDs must be S1 through S5")
    return ids


def model_response_schema(available_ids):
    ids = _reference_ids(available_ids)
    if not ids:
        raise AnswerContractError("No evidence: return insufficient evidence without calling the model")
    schema = deepcopy(MODEL_RESPONSE_SCHEMA)
    schema["properties"]["citation_ids"]["items"]["enum"] = sorted(ids)
    return schema


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise AnswerContractError("Duplicate JSON field")
        result[key] = value
    return result


def parse_model_answer(raw_json, available_ids):
    allowed = _reference_ids(available_ids)
    if not isinstance(raw_json, str) or len(raw_json.encode("utf-8")) > MAX_MODEL_RESPONSE_BYTES:
        raise AnswerContractError("Model response must be bounded JSON text")
    try:
        payload = json.loads(raw_json, object_pairs_hook=_unique_object)
    except json.JSONDecodeError as error:
        raise AnswerContractError("Model response is not valid JSON") from error
    if not isinstance(payload, dict) or set(payload) != {"status", "answer", "citation_ids"}:
        raise AnswerContractError("Model response has missing or unexpected fields")
    status, answer, citations = payload["status"], payload["answer"], payload["citation_ids"]
    if status not in ("answered", "insufficient_evidence"):
        raise AnswerContractError("Unknown answer status")
    if not isinstance(citations, list) or any(not isinstance(c, str) for c in citations):
        raise AnswerContractError("citation_ids must be a list of strings")
    if len(citations) > 5 or len(citations) != len(set(citations)) or set(citations) - allowed:
        raise AnswerContractError("Duplicate, excessive, or unknown citation IDs")
    if status == "answered":
        if not isinstance(answer, str) or not answer.strip() or len(answer) > MAX_ANSWER_CHARS or not citations:
            raise AnswerContractError("Answered responses need bounded nonempty text and source IDs")
        answer = answer.strip()
    elif answer is not None or citations:
        raise AnswerContractError("Insufficient evidence requires a null answer and no citations")
    return ModelAnswer(status, answer, tuple(citations))
