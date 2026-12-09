# Implementation status

Updated 9 December 2026. [Scope](project-scope.md) defines the local release; [roadmap](roadmap.md) tracks tasks; [handoff](handoff.md) gives continuation instructions. [Retrospective](retrospective.md) consolidates the history and lessons.

## Current position

The local prototype's browser/API/retrieval/inference workflow is implemented. No answering approach has passed quality acceptance. The two-strategy decision cycle is complete, neither candidate is nominated, and a local model constraint review is proposed. The final 40-question release evaluation remains untouched.

The default remains generative/grounded-v1 with qwen3:1.7b on Ollama 0.40.21. The proposed qwen3:4b-instruct replacement is not installed or tested. An unverified badge remains appropriate; neither an HTTP success nor an exact citation is a quality pass.

| Area | Implemented / demonstrated | Remaining for the local release |
| --- | --- | --- |
| Foundation and sources | Python/Flask, five pinned documents, 55 source-linked passages | Clean setup and final checkpoint |
| Retrieval | BM25 default, preserved MiniLM/RRF experiments and original freeze | Fix only demonstrated coverage defects; no new campaign required |
| Runtime | Pinned local client, identity/resource/context guards and real inference | Resolve one viable local model/answering configuration |
| Browser/API | Workspace/Collection, literal display, source inspection, errors and concurrency | Selected candidate's real browser/model walkthrough and human usability/accessibility review |
| Generated and exact modes | Strict contracts, citation mapping, exact source slices | Evidence sufficiency and supported-response completion still fail |
| Evaluation | 61 real HTTP requests across four answering rounds, plus two fixed instruction controls | Viable candidate, fresh final set/review and release gate |
| Delivery | Current guides, organised history, retained reports and continuation handoff | Clean setup, quality-accepted demo and release checkpoint |

## Latest decision screen

| Candidate | Supported correct | Unsupported refused | Outcome |
| --- | --- | --- | --- |
| answerability-v1 | 2/4 | 4/4 | False refusals: blueprint removal, uppercase keys |
| quote-gate-v1 | 3/4 | 4/4 | False refusal: JSON Content-Type |

Decisive evidence was present in both contexts for every supported question. These are assistant-reviewed exposed development cases under owner delegation, not independent final validation. The predeclared screen required all four supported and four unsupported cases correct. Neither proceeded to the 19-case regression stage; no third strategy was added. See [the bounded comparison](experiments/generation/bounded-answering-decision-v1.md).

## Verified boundaries and remaining uncertainty

The latest implementation checkpoint has 169 Python tests and seven Node contract tests passing. Controlled real HTTP/browser QA covers source display, request states, error/refusal presentation, Unicode excerpt matching and altered-text rejection. Wheel staging previously verified nested runtime files. These mechanics do not establish general answer accuracy, clean-machine setup, independent accessibility conformance or release readiness.

All 20 frozen retrieval inputs remain unchanged. Historical held-out retrieval results are preserved, with small-sample/label limits; the held-out set is now exposed. Exact-excerpt integrity passed 19/19 live outputs, but that experiment refused none of nine unsupported questions. More detailed measurements and the full outcome history are in [the retrospective](retrospective.md) and [evaluation index](../evaluation/README.md).

## Next milestone

Resolve [proposed decision 0007](decisions/0007-local-model-constraint-review.md), retaining the product scope and existing computer. Any replacement comparison needs resource/adapter/identity checks and explicit stop conditions. A development pass nominates a candidate; only subsequent final acceptance and local release checks can complete the assistant scope. Existing experimental implementations do not all need to ship.
