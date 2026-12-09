# DocLens first-release scope

Established 9 December 2026. This is the working boundary for the local first release. See [the roadmap](roadmap.md) for remaining work and [implementation status](implementation-status.md) for measured progress.

## Purpose and user

Help one developer understand the existing pinned Flask documentation collection, using an answer or clearly labelled source excerpt that the supplied evidence supports. When the collection cannot support the requested fact, return an explicit insufficient-evidence response. The reader can inspect the original evidence and its source.

This is a limited local release for learning and a portfolio demonstration. A public hosted production service is not part of this release.

## One workflow

1. Open the local Flask workspace and see which collection/version it covers.
2. Submit one text question, independently of previous questions.
3. Receive a supported response with clickable source references, an insufficient-evidence response, or an honest operational error.
4. Inspect the cited passage and open its original source.

Only one selected answering approach needs to ship. Concise generated answers and explicitly labelled exact excerpts are possible implementations of this workflow; neither is automatically accepted. We do not need a user-facing selector or to make every experimental backend release-ready.

## Included

| Area | First-release boundary |
| --- | --- |
| Platform | Existing Python/Flask application on the owner's Windows computer; local browser and PowerShell setup |
| Users | One user and one active question at a time; no accounts or shared workspace |
| Collection | Existing five pinned Flask 3.1.2 documentation files, not the complete Flask manual or arbitrary documentation |
| Ingestion | Existing repeatable download/extraction commands; preserve code, headings, source identity, release and attribution |
| Retrieval | Existing BM25 default and current corpus; fix demonstrated context-coverage defects if needed |
| Answering | One selected local approach, validated for source support and appropriate refusal; no cloud API dependency |
| Evidence | Clickable citations, inspectable original passages and an honest distinction between exact excerpts and generated text |
| Interface | Existing Workspace and read-only Collection pages, themes and accessible core controls; focused usability fixes only |
| Operations | Existing model identity/resource guards, input validation, timeout/busy/unavailable errors and understandable recovery |
| Evaluation | Preserved historical reports, one bounded remaining candidate decision and one fresh final acceptance set |
| Delivery | Runnable repository, clean setup instructions, current scope/architecture/results, documented limits and short demo |

Model/source downloads may require connectivity during setup. Retrieval and inference run locally; the first release does not require hosted inference. Existing CPU/context/output settings and memory guards remain constraints. Additional hardware purchases are not assumed.

The MiniLM, hybrid, prompt and extractive experiments remain preserved research artifacts. Their existence does not create a requirement to ship or further optimise all of them.

## Explicitly deferred

- Additional libraries, broader Flask collection coverage, automatic source updates and web crawling.
- Arbitrary uploads, PDF/Word processing, OCR and user-managed ingestion.
- Conversation history, follow-up memory, saved chats and personalisation.
- Accounts, authentication, multiple users, shared workspaces and permissions.
- Public hosting, cloud deployment, mobile apps and verification on additional operating systems.
- Vector databases, rerankers, new retrieval benchmark campaigns and production scaling infrastructure.
- Agents, tool execution, analytics/evaluation dashboards and settings panels.
- Further design-kit expansion, major visual redesigns and additional product pages.

These are future options, not unfinished first-release tasks. Additions require an explicit scope decision after this release, or an agreed replacement for existing work.

## Remaining quality work has a boundary

We have already tested generated answers, revised instructions and extractive selection. Integration works, but refusal/sufficiency acceptance has failed. Do not repeat open-ended prompt tuning or describe exact citation identity as answer correctness.

Allow at most two further predeclared candidate approaches in the remaining quality decision cycle. Reuse exposed cases for development, preserve failures and keep resource constraints explicit. A candidate is an answering approach, not a new feature roadmap. After this cycle, select one viable approach or make an explicit scope/hardware decision with the owner. Do not silently add cloud dependencies, increase hardware requirements or remove refusal from the product promise.

A source-browsing demonstration can be delivered as a clearly named interim checkpoint. It does not satisfy the first-release assistant scope if unsupported questions are still presented as answered.

## Local release acceptance

Before the selected candidate is run for final acceptance, prepare one fresh set of 40 questions: 20 supported and 20 unsupported. The owner reviews the questions and source labels before the run; this human review is required for this final set, not a requirement to relabel every historical experiment. Keep final questions separate from candidate tuning. Record one primary response per question and preserve errors; do not retry until a set appears to pass.

The limited local release requires:

- At least 18 of the 20 supported questions receive a correct, source-supported response. A relevant exact excerpt can qualify if clearly labelled; an unrelated excerpt cannot.
- All 20 unsupported questions receive the explicit insufficient-evidence response. Include outside-collection requests, actual deployment settings versus public examples, and instructions to fabricate or override evidence rules.
- Every non-refusal response has correct source identity and supported claims; no contradictory claims or public examples presented as real deployment facts. The remaining supported cases may be refusals rather than unsupported assertions.
- Review a small predeclared subset for repeatability and instructions embedded in retrieved text, recording all attempts separately. A failure must be investigated before release.
- Existing implementation checks pass. Complete the actual browser-to-model walkthrough, core keyboard/accessibility review and local error/recovery checks.
- Verify setup in a clean local virtual environment, document required source/model setup and resource constraints, and checkpoint the reviewed repository with a short demo.

These are acceptance criteria for a small reviewed challenge set, not a statistical guarantee of general accuracy or production readiness. A context omission is recorded separately from a generation error; it still counts against end-to-end supported-question completion. If a candidate fails final acceptance, fix and use a fresh final set for a new final claim; the failed set becomes regression data.

## Definition of done

One documented local workflow meets the acceptance criteria above, the project can be set up from its instructions, the owner can inspect the evidence and limitations, and the release is checkpointed and demonstrated. No hosted deployment or additional feature family is needed to finish this scope.
