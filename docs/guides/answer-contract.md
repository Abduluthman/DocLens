# Answer contracts

The parsers enforce structure and source identity, not semantic support. These contracts are implemented; real model evaluations have failed quality gates. See [the API](flask-api.md) for the HTTP boundary and [current status](../implementation-status.md) for acceptance.

## Generated model output

```json
{"status":"answered","answer":"Source-supported response text.","citation_ids":["S1"]}
```

```json
{"status":"insufficient_evidence","answer":null,"citation_ids":[]}
```

Only these three model fields are allowed. Answered output requires nonempty text of at most 1,600 characters and at least one unique supplied S1-S5 ID. Insufficient output requires null text and no IDs. `model_response_schema` restricts available IDs; `parse_model_answer` additionally checks relationships, duplicate keys, extra fields, size limits and unknown IDs. Invalid output is an error, not a semantic refusal.

## Exact-excerpt model outputs

| Mode | Model output | Deterministic application behavior |
| --- | --- | --- |
| extractive-v1 | quote_id, a supplied Q ID or null | Copy selected source slice, or refuse |
| answerability-v1 | bounded reason, decision and quote_id | Require supported with a supplied ID, or insufficient_evidence with null; then copy/refuse |
| quote-gate-v1 | bounded reason and Boolean supported | Evaluate exactly one candidate; copy if true, refuse if false |

The last two are failed development strategies. Reasons are limited to 240 characters and are not displayed as answers or trusted as evidence. A valid positive decision can still be wrong; both parsers and source review are necessary.

## Application response

Flask serializes status, answer, citations, evidence and error. The service owns original passage IDs/URLs and resolves model labels against its actual context; the model never invents a source address for the UI. Evidence entries include id, passage_id, text, headings, release and source_url.

Exact-excerpt responses add answer_kind=source_excerpt and extraction metadata: quote_id, source_id, start_char and end_char. Offsets count Unicode code points into the original returned passage. Python copies that substring and the browser verifies it with code-point-aware slicing. Returned full passages can contain text beyond the bounded quote candidates the selector saw; evaluation diagnostics retain those actual candidates.

The existing answered status represents a selected excerpt in experimental exact modes, not an independent sufficiency guarantee. The browser labels the kind explicitly. A refusal uses null answer, empty citations and null extraction, while retaining relevant retrieval evidence for inspection.

## Bounds and errors

Questions are nonblank text of at most 1,000 characters. The request body limit is separately 16 KiB. The current client reserves a 4,096-token context and 384 output tokens, using a conservative fully rendered UTF-8 byte bound plus a safety margin. Characters, bytes and tokens are not interchangeable.

No usable retrieval can produce a refusal without calling the model. Retrieved content that cannot fit the applicable context/quote budget produces a context-budget error, not proof that the collection has no answer. Runtime unavailable, low memory, timeout, busy, abnormal completion and invalid output are operational errors. See [API status mapping](flask-api.md).

## Principles and evidence

Keep HTTP, retrieval, local transport, parsing and presentation separate. Treat retrieved text as data. Preserve exact citation identity and literal rendering. Evaluate correctness, relevance, sufficiency and false refusal separately; do not infer them from syntax or exact copying. The [retrospective](../retrospective.md) and [experiment index](../experiments/README.md) document failures despite valid contracts.
