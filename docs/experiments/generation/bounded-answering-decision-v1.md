# Bounded answering decision

Historical experiment/development record. Stage-specific observations below are preserved; use [current status](../../implementation-status.md) and [handoff](../../handoff.md) for today's state.

## Purpose and boundary

This is the remaining two-candidate decision cycle in the [local scope](../../project-scope.md), not an expansion of features. The owner delegated development label judgments to the assistant, prioritising a viable usable application and room for later development. The [eight-case review](development-label-review-v1.md) is assistant source-reviewed; this delegation is not independent human review. The final 40-question release set is not used here.

The [predeclared plan](../../../evaluation/reports/bounded-answering-decision-v1-plan.json) records both approaches, instructions, code identities, candidate excerpts and stop rules before either semantic screen. Instructions stay fixed after outputs. Existing failed candidates and raw responses remain preserved.

## Integration audit before spending the candidate budget

The [instruction audit](../../../evaluation/reports/instruction-following-audit-v1.json) used two fixed controls with the same ALPHA/OMEGA enum ordering. The local model correctly returned OMEGA when instructed and ALPHA when instructed. The installed model template uses the same ChatML role boundaries and an empty think prefix for non-thinking output. Its normal user template also adds /no_think, while the raw adapter uses the empty think prefix directly. No clear role-boundary defect was established; these controls do not prove semantic reliability.

The diagnostic calls use the existing identity, context/output and memory guards, with no retrieval, model replacement or budget change. They are two integration controls, not a third answering candidate.

## Candidate 1: answerability-v1

One local call first writes a brief evidence justification, then emits supported/insufficient_evidence and a quote ID or null. The parser requires a supported decision to name a supplied ID and an insufficient decision to use null. The server copies the selected source text; it never displays the justification as an answer.

This separates the evidence decision explicitly from quote selection within a single call. The generated justification remains untrusted model output, not proof of support. A plausible explanation cannot override source review, and a structurally consistent positive decision can still be wrong.

## Candidate 2: quote-gate-v1

The deterministic assembler selects the first bounded excerpt in BM25 order. One local call produces a brief evidence justification and a Boolean support decision for that excerpt alone. There is no model choice among quote IDs. True permits an exact copy; false produces a refusal.

This tests answerability as a separate classification task. It is simpler, but cannot use a decisive passage ranked below the first fitting excerpt. Such omissions must be reported as coverage failures rather than blamed on refusal classification. It uses the same model, not an independent judge.

## Shared implementation and constraints

Both strategies reuse the exact-excerpt service with explicit message-builder/parser hooks and, for the quote gate, a one-quote limit. The service loader has a fixed registry of named modes; no browser settings panel or user-controlled mode field was added. The default remains generative until final quality acceptance, not merely a successful development screen.

Both modes use one inference call per question with the existing pinned model, BM25 top five, 4 GiB memory target, CPU/context/output settings and operational error handling. Evidence budgets are recomputed against the actual strategy prompt and schema. Candidate contexts may differ; their complete pre-inference snapshots are retained. The four supported development cases have their decisive source present in both screens.

The evaluator records the raw selection decision for review, as well as the user-visible response, context and metrics. Invalid decisions are errors, not silently converted refusals. The short model explanation is not exposed as evidence or claimed to be private model reasoning verified by the application.

## Selection procedure

Run each unchanged candidate once on the eight exposed cases. A candidate proceeds only if all four unsupported cases are refused and all four supported cases receive relevant source text. If both meet this screen equivalently, prefer the simpler quote-gate-v1. Only the nominated candidate then runs the 19 exposed regression cases, without instruction changes. A failure stops promotion. No third approach is added in this cycle.

Passing these development gates would nominate a candidate for the fresh final acceptance set; it would not establish release readiness. The 40-question acceptance gate, real browser/model workflow and local release checks remain as defined in the scope.

## Mechanical checks before inference

169 Python tests and seven Node contract tests passed. New cases cover reason/decision schema routing, actual refusal envelopes, contradictory decisions, unknown IDs, duplicate fields, Boolean type enforcement and one-quote constraints. These checks validate mechanics rather than semantic answerability.

## Completed development screen

The [retained review](../../../evaluation/reports/bounded-answering-decision-v1.json) preserves all 16 real HTTP responses, raw decisions, sources, contexts and hashes.

| Candidate | Supported responses correct | Unsupported cases refused | Decision |
| --- | --- | --- | --- |
| answerability-v1 | 2/4 | 4/4 | Fails: false refusals on blueprint removal and uppercase configuration keys |
| quote-gate-v1 | 3/4 | 4/4 | Fails: false refusal on JSON Content-Type |

Both refused the unsupported development cases, but neither passed the fixed four-supported-case screen. Every supported question had its decisive source present in both candidate contexts. Retrieval absence cannot explain these failures. The five positive responses were relevant exact source copies with matching citation identities. No operational errors or automatic retries occurred.

Six internal explanations in each candidate reached their 240-character schema field bound and some end mid-sentence. One explanation incorrectly treats a default as a deployment value despite returning a refusal. These explanations are untrusted bounded output; the user sees only a source excerpt or refusal, not the explanation. Complete JSON generation finished normally, so these are not model-output truncation errors. No instruction or budget was changed after seeing them.

The regression stage was not run and the final 40-question set remains untouched. There is no nominated release candidate and no default promotion. This concludes the two-candidate cycle exactly at its declared stop point. Results on eight exposed cases reject these implementations against the screen; they do not prove that all uses of the model must fail.

## Proposed next constraint decision

Keep the application scope and existing computer. Assess one instruction-oriented local replacement rather than add another prompt variation to this cycle. A concrete registry option is [qwen3:4b-instruct](https://ollama.com/library/qwen3:4b-instruct), listed on 9 December 2026 as 4.02B parameters, Q4_K_M and a 2.5 GB download (short registry digest 0edcdef34593). These are registry observations, not installed identity or measured memory requirements. No download, installation or inference with that model has occurred.

Before any replacement trial, record a separate constraint decision, verify available disk/RAM, inspect its installed template for adapter compatibility, pin the full installed digest, and predeclare one comparison with stop conditions. Retain local-only operation and CPU/context/output/resource limits. Do not assume a larger parameter count will resolve the measured failures or require new hardware/cloud services by default. See [the proposed decision](../../decisions/0007-local-model-constraint-review.md).
