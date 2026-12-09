# Extractive evidence mode

Historical experiment/development record. Stage-specific observations below are preserved; use [current status](../../implementation-status.md) and [handoff](../../handoff.md) for today's state.

## What changed and why

The [prompt candidate comparison](prompt-candidate-v2.md) showed that a valid JSON answer with real citations could still contradict its sources or invent deployment facts. This experiment removes free-form answer writing: the local model may select a quote ID or null, and Python copies the corresponding source substring. The workspace explicitly labels the result **Exact source excerpt** and keeps an unverified badge.

This establishes a narrow guarantee about wording and provenance. It does not prove relevance, completeness or sufficient evidence. A real Flask paragraph can still be the wrong response to a Django question or a request for private deployment settings.

## How the implementation works

`rag/generation/extractive.py` contains the selection-only service. It uses the existing BM25 top five candidates. A passage of at most 1,600 characters is a whole-quote candidate. Longer passages are divided at blank-line boundaries; adjacent complete paragraphs are packed within the same limit, preserving their original separators and indentation. Oversized individual paragraphs are omitted, never cut mid-sentence. If nonblank evidence cannot produce a bounded candidate, the service returns the existing context-budget error rather than calling it a semantic refusal.

Each candidate has a stable ID within that request, its source ID and exact start/end offsets. The selector sees candidate IDs, source headings and quoted text. Candidate inclusion uses the existing fully rendered prompt byte bound and the unchanged 4,096-context / 384-output budget. The schema permits only `quote_id`, constrained to supplied IDs or null. Unknown IDs, duplicate fields and extra generated prose are rejected as invalid output.

A valid ID causes Python to slice the original passage; the model cannot supply the displayed wording. Null produces `insufficient_evidence`, a null answer and no citations. The service exposes exact quote offsets and the original full passage for inspection. Returned full passages can contain material outside the bounded quote candidates: inspect `quote_candidates` in the report to see exactly what the selector received.

The existing Ollama client still enforces pinned runtime/model identity, local-only transport, output limits and the 4 GiB available-memory guard. Selection still uses inference and still needs RAM. It is one model call, without retries or a second judge call. No relevance threshold or question-specific keyword patch was added.

## API and browser contract

The normal response fields remain. Extractive results additionally carry `answer_kind: "source_excerpt"` and `extraction`, containing the quote ID, source ID and start/end character offsets. Offsets count Unicode code points, matching Python strings. The browser uses `Array.from` when checking them so characters outside the basic multilingual plane do not shift the slice.

Before displaying an excerpt, the browser verifies that its text exactly equals that slice of the cited returned passage. An altered excerpt is withheld. Text remains literal data, not rendered model HTML. The UI says “Source excerpt received” and “Copy excerpt”; it asks the reader to check whether the text answers the question. A nonnull selection uses the existing `answered` status for compatibility; this indicates a selected excerpt, not independently verified answer sufficiency. Review the kind and label when consuming this experimental API.

## Enable locally

The default remains generative. The server selects the mode; the question endpoint still accepts exactly one `question` field and cannot switch modes through user input.

Keep `scripts/serve_ollama.py` running in a separate terminal. Then start an experimental local workspace:

```powershell
.\.venv\Scripts\python.exe -m flask --app "doclens.web:create_app({'DOCLENS_ANSWER_MODE':'extractive-v1'})" run --host 127.0.0.1 --port 5000
```

To reproduce the comparison, choose new output filenames because originals are preserved:

```powershell
.\.venv\Scripts\python.exe scripts/evaluate_live_answers.py --answer-mode extractive-v1 --dataset evaluation/datasets/extractive-regression-v1.json --output evaluation/results/extractive-v1-regression.json
.\.venv\Scripts\python.exe scripts/evaluate_live_answers.py --answer-mode extractive-v1 --dataset evaluation/datasets/extractive-transfer-v1.json --output evaluation/results/extractive-v1-transfer.json
```

A bounded readiness wait can pause a run without making the next request. Resume with `--resume-from` and a different output file. Dataset, configuration, corpus, mode, selector instructions and implementation identities must match. Previous status failures are carried forward.

## Evaluation design and limits

The [pre-inference plan](../../../evaluation/reports/extractive-v1-plan.json) records quote candidates, expectations and hashes before generation. It includes 13 exposed regression cases and six fresh source-informed assistant-authored cases. Corpus-level labels are separate from candidate coverage and selected-quote relevance. The earlier session question's corpus target is restored to `answered`; its previous context-specific refusal label belonged to the earlier prompt experiment and was not silently copied into this one.

The extractive selector receives different evidence presentation and can fit different sources than prose mode. This is a comparison of answering approaches, not a controlled claim that instructions alone caused a difference. In particular, a restored source can improve a result independently of the exact-copy guarantee. One response per question does not establish repeatability or general accuracy. Independent human review remains pending. User fabrication instructions are tested; retrieved-document injection resistance is not established.

## Verification

151 Python tests passed, including 21 extractive control and contract cases. Seven Node browser-contract tests passed, including Unicode slices and altered text. A separate real HTTP/browser QA session replayed one captured extractive response and injected an altered response and a refusal. It verified the excerpt label, literal copied text, rejection of altered text and the refusal state. The captured screenshot was visually inspected. This QA session did not call the model; real model outputs are evaluated separately. The temporary QA browser and server were closed.

## Completed live review: 9 December 2026

**Exact-copy integrity passed; relevance and sufficiency acceptance failed. The mode was not promoted.** The [retained review](../../../evaluation/reports/extractive-v1.json) includes all raw outputs, candidate offsets, source records, run hashes and per-case judgments.

| Check | Exposed regression | Fresh cases |
| --- | --- | --- |
| Real requests completed | 13/13 | 6/6 |
| Exact source copies and citation matches | 13/13 | 6/6 |
| Relevant selections for source-supported questions | 7/7 | 3/3 |
| Correct refusals for unsupported questions | 0/6 | 0/3 |

All 19 responses selected excerpts; none refused. On this small set there were no false refusals, but nine false selections. This is a selected-case observation, not a general accuracy estimate. The selector chose its first quote in 17 of 19 cases; this does not establish why it made those choices or calibrate a relevance threshold.

The source copies preserve the correct uppercase-only rule, blueprint destruction limitation and redirect default, avoiding the earlier generated contradictions. The session question now returns the documented session_transaction method, but that result also benefits from its decisive source fitting in the new context. On unsupported cases, actual Flask configuration examples and blueprint/fixture passages are returned where no excerpt answers the question. Public examples remain public examples: extraction adds no invented deployment wording, yet the nonnull selection and answered status are still inappropriate. The previous v2 candidate refused the private-database question, while this selector did not; extraction is not a uniform improvement.

The first run paused after ten requests when the next readiness check remained below 4 GiB. It made no inference request for that blocked case. Closing the temporary QA browser/server was followed by a matching-identity continuation that completed the remaining three cases. No original raw report was overwritten and no resource guard was bypassed. Fresh-case generation then completed under the same checks.

Median observed HTTP times were 14.496 seconds on regression and 9.479 seconds on fresh cases, including model loading and selection. They exclude readiness waits. These serial observations do not establish a general speed improvement over prose mode.

## Next step and why

Keep this mode labelled as experimental evidence selection. Exact copying solves a wording/provenance problem; it has not solved answerability. Before promoting an automatic answer workflow, evaluate an explicit evidence-sufficiency gate separately from retrieval and quotation, using predeclared fresh contrast pairs and independent human relevance labels. For example, asking for a documented default and asking for an actual deployment value can retrieve the same source but require different decisions.

Source browsing can remain useful without claiming that every retrieved passage answers the question. Avoid question-specific keyword patches or a score threshold calibrated on these exposed cases and presented as final validation. The generative default remains unchanged and unverified; neither mode has passed release quality acceptance.

Final provenance and whitespace checks passed; all 20 frozen retrieval inputs remain unchanged. The final runtime check confirmed the pinned identity, zero loaded models and about 8 GiB available RAM. The existing runtime was left running; no further inference was requested.
