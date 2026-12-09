# Journeys and response patterns

## Ask → understand → inspect

1. See the pinned collection before asking. Enter a specific question.
2. Submit once; preserve the question and show a pending text label. Reject a concurrent submit.
3. On answered, render escaped answer text and only supplied citation identifiers. Put evidence within one focus action of the answer.
4. Activate S1 to focus the inspector. Read literal evidence, pinned release and source lines. Open the original for surrounding context.
5. Ask a follow-up as an independent request: the current API has no conversational memory.

The prototype uses the same authored application-factories example regardless of input, and explicitly says so while displaying it. Its 650ms delay is a demo transition, never a latency measurement. Scenario controls exist only for review and must not ship in the product.

## Evidence gap

Show “I couldn’t find enough evidence in this collection to answer that question.” Keep the question. Offer collection review and narrower wording. Do not make the user restart the application. Do not reinterpret an HTTP failure as an evidence gap.

## Local runtime recovery

Memory: show measured available memory only when actually supplied by a readiness check; explain the 4GiB target. Never display the historical 2.35GiB example as a current measurement. Runtime offline: explain how to start the configured runtime. Busy: ask the user to wait. Timeout: offer a shorter question and explain that server work may continue. Invalid output: no partial answer. Context too large: narrow context on the server, not an imaginary frontend setting.

## Responsive behaviour

Desktop uses side-by-side answer and source where width permits. Tablet stacks source below answer. Mobile keeps the source in normal document flow; citation activation scrolls and focuses it. Do not create a narrow, fixed-height evidence drawer with nested scrolling. Navigation remains labelled and horizontally scrollable when necessary. Keep theme control available in the header.

Documents, Evaluation and Settings are representative read-only views. Document ingestion, model switching, retriever selection, persistence and exports require backend work and must not be advertised as working settings.

## State overview

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Pending: Valid question
    Pending --> Answered: Answer and citations
    Pending --> EvidenceGap: Insufficient evidence
    Pending --> Recovery: Runtime or request failure
    Answered --> Pending: New question
    EvidenceGap --> Pending: Narrower question
    Recovery --> Pending: Explicit retry
```

Pending is the only phase the current non-streaming API can reliably show. Retrieval and generation subphases need backend signals before becoming UI states.
