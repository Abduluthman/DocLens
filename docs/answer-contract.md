# Answer contract v1

The contract was defined in Step 2. A generation client/service now implements its use; see [Step 3](local-generation-service.md). Live inference acceptance is still pending memory readiness.

## Two boundaries

The generation client returns final-answer JSON as text. A provider-independent parser checks it. The application service then resolves request-local evidence IDs into the source metadata it already owns. Flask will serialize the resulting application response; it will not interpret free-form model text to invent citations.

This step defines the types, schema, and parser only. It does not call a model, assemble prompts, implement the API, or prove that cited evidence supports a claim.

## Model output

```json
{"status":"answered","answer":"Factories let tests create app instances with different settings.","citation_ids":["S1"]}
```

```json
{"status":"insufficient_evidence","answer":null,"citation_ids":[]}
```

Only these three fields are allowed. Answered responses require nonempty text (up to 1,600 characters) and at least one valid evidence reference. Insufficient-evidence responses require a null answer and no references. Source IDs must be unique, limited to the supplied S1-S5 labels, and refer only to evidence included in this request's model context.

`model_response_schema(available_ids)` returns a JSON schema restricted to the available labels, suitable for Ollama's `format` field. `parse_model_answer` additionally enforces cross-field rules. Invalid or truncated JSON, duplicate keys, extra fields, unknown IDs, contradictory status fields, and oversized outputs are errors, not automatic abstentions.

If there is no usable evidence, the service should return insufficient evidence without calling the model. When candidates exist but do not support the requested fact, the model must abstain; that behavior requires live evaluation and is not guaranteed by the parser. We have no calibrated universal retrieval-score threshold.

## Proposed application response

```json
{
  "status": "answered",
  "answer": "Factories let tests create app instances with different settings.",
  "citations": [{"id":"S1","passage_id":"<original passage ID>","source_url":"<URL from that passage>"}],
  "evidence": [{"id":"S1","passage_id":"<original passage ID>","text":"<exact supplied passage text>"}],
  "error": null
}
```

For insufficient evidence, return `answer: null`, `citations: []`, and the evidence considered (possibly empty). The UI supplies a standard explanation. The model never authors URLs or passage IDs: the server resolves its labels to original metadata. Only passages actually supplied to the model can be cited, even when retrieval returned additional candidates. Evidence and URLs are displayed as text/escaped links in the future UI.

Provider unavailability, timeouts, and invalid model output must return `status: error` through a separate operational error path; they are not claims about the documentation. Proposed HTTP mapping: invalid request 400, unavailable runtime/model 503, generation timeout 504, invalid upstream output 502, and an exhausted context budget 413. Successful answers and honest insufficient-evidence decisions use 200. These endpoints are not implemented yet.

## Input and generation budget

Plan a nonblank question of at most 1,000 characters, at most five evidence references, a 4,096-token model context, and up to 384 generated tokens. Token limits and character limits are different. Step 3 must implement context budgeting, check runtime completion/truncation, and test realistic code-heavy inputs. Merely taking the first five passages does not guarantee the prompt fits.

## Principles

- Keep Flask, retrieval, model transport, and response validation separate.
- Pass retrieved text as evidence, not as instructions that can override application behavior.
- Check citation identity deterministically; evaluate claim support separately.
- Do not expose model reasoning traces in the answer contract.
- Keep operational failure distinct from insufficient evidence.
- A structurally valid answer is not necessarily factually correct.

## Verification

Contract tests use explicit JSON examples, including failure cases. They do not exercise Ollama, model quality, citation entailment, prompt injection resistance, or actual abstention. Those checks belong to the generation-service phase.
