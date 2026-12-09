# 0006: Bounded local first release

Date: 9 December 2026

Status: Accepted scope boundary following the owner's instruction to focus on the current scope. Answer-quality and release acceptance remain open.

## Context

The browser/API/retrieval/local-runtime workflow is implemented. Repeated evaluations show that structural success is distinct from grounded answers: prose can contradict evidence, and exact excerpts can be irrelevant. Continuing feature expansion or open-ended prompt tuning would obscure the actual release blocker.

## Decision

Deliver one local, single-user question-to-evidence workflow over the existing five pinned Flask documents. Ship only one answering approach once it meets the [scope acceptance criteria](../project-scope.md). Preserve experimental approaches without requiring all to become release features.

Bound the remaining quality decision cycle to at most two predeclared candidate approaches, then select a viable approach or make an explicit scope/hardware decision. No additional hardware or cloud dependency is assumed. Use one fresh 40-question human-reviewed final set and the local usability/setup checks before release.

Hosting, broader sources, uploads, history, accounts, scaling infrastructure, new retrieval campaigns and design expansion are deferred. A browsing-only demonstration is an interim milestone, not silent completion of an assistant that must refuse unsupported requests.

## Tradeoffs

The limited collection and single-question workflow constrain usefulness but make provenance, evaluation and local setup tractable. A small final challenge set is a practical acceptance gate, not a general accuracy guarantee. The finite experiment cycle may expose a model/hardware limitation that requires an owner decision rather than more implementation.

## Evidence and follow-through

See [current status](../implementation-status.md), [roadmap](../roadmap.md), [prompt evaluation](../experiments/generation/prompt-candidate-v2.md) and [extractive evaluation](../experiments/generation/extractive-selection-v1.md). No runtime behavior or historical experiment is changed by this scope decision.
