# 0007: Review the local model constraint

Date: 9 December 2026

Status: Proposed next constraint decision. No replacement model installed or activated.

## Context

The scoped two-candidate cycle is complete. Both strategies correctly refused four unsupported development cases, but answerability-v1 answered only two of four supported questions and quote-gate-v1 answered three of four. Decisive evidence was present for all supported cases. Neither meets the predeclared screen; no candidate proceeds to regression or final acceptance.

## Proposal

Preserve the local single-user product scope and assess one instruction-oriented model replacement on the existing computer. A concrete option to assess is qwen3:4b-instruct. The [official registry](https://ollama.com/library/qwen3:4b-instruct), checked 9 December 2026, lists 4.02B parameters, Q4_K_M, a 2.5 GB download and short digest 0edcdef34593. This is not a full immutable installed identity or a RAM-fit/quality guarantee.

This would be a separate model-constraint decision, not a third strategy silently appended to the exhausted cycle. Before new inference, declare the comparison and stop conditions, measure available resources, pin installed identity and verify the template/adapter. Keep local-only operation and current CPU/context/output/resource constraints. Additional hardware purchases and cloud inference are not assumed.

## Tradeoffs and status

A larger model consumes more disk/RAM and may be slower on CPU. Quality improvement remains a hypothesis. The existing Flask/evidence/service boundaries allow a model replacement without expanding the collection or product feature set. The current model and defaults remain unchanged, and the final acceptance set is not consumed. If a practical replacement is not viable, make an explicit scope decision rather than relabel unsupported responses as acceptable.

## Evidence

See [the bounded comparison](../experiments/generation/bounded-answering-decision-v1.md) and its retained review. Development judgments were delegated to the assistant; no independent human review is claimed.
