# Local first-release roadmap

Updated 9 December 2026. The [scope](project-scope.md) defines the release boundary. Checkmarks below mean implemented or completed as stated; they do not imply model-quality acceptance. Historical experiments remain available through [implementation status](implementation-status.md).

## 1. Existing foundation and workflow: implemented

- [x] Python project, Flask factory, virtual environment and Git retrieval checkpoint.
- [x] Five pinned Flask documents, provenance and repeatable source collection.
- [x] Extract 55 source-linked passages with code and headings preserved.
- [x] BM25 retrieval; semantic and hybrid comparison artifacts preserved.
- [x] Frozen retrieval evaluation and integrity manifest.
- [x] Install/identify local runtime and model; enforce resource and context limits.
- [x] Implement local generation, response validation, citation mapping and CLI.
- [x] Implement Flask question API and real HTTP-to-model integration.
- [x] Implement browser Workspace, read-only Collection, evidence inspection and error states.
- [x] Implement named prompt experiments and explicitly labelled exact-excerpt mode.

## 2. Initial evidence and diagnosis: completed

- [x] Preserve retrieval measurements and source-informed evaluation datasets.
- [x] Complete 45 real HTTP-to-model requests across the initial, prompt-candidate and extractive evaluations.
- [x] Record contradictions, unsupported answers, irrelevant selection, resource pauses and timings.
- [x] Verify exact-copy integrity separately from relevance/sufficiency.
- [x] Verify implementation mechanics: latest checkpoint has 151 Python tests and seven Node contract tests passing.
- [x] Establish a bounded local first-release scope and explicit deferrals.

These results identify the quality blocker; neither generation nor extraction has passed release acceptance.

## 3. Remaining answering decision: release blocker

- [x] Prepare eight exposed development cases; the owner delegated source-label judgments to the assistant. No independent human review is claimed.
- [x] Predeclare and freeze two approaches and their comparison procedure under existing hardware constraints.
- [x] Evaluate both fixed candidates through 16 real HTTP requests; both refused 4/4 unsupported cases but falsely refused supported questions with decisive evidence present.
- [ ] Resolve the [proposed local model constraint decision](decisions/0007-local-model-constraint-review.md). Neither candidate passed; the two-candidate cycle is closed. No third strategy, regression run or final acceptance run was started; the next step is the model constraint review.
- [ ] Integrate only the selected approach and resolve demonstrated defects in the core workflow.

Do not add collections, redesign the application, launch a new retrieval campaign or iterate indefinitely on instructions. Keep earlier candidates as inspectable experiments rather than parallel release requirements.

## 4. Fresh final acceptance: not started

- [ ] Prepare one untouched 40-question set: 20 supported, 20 unsupported; obtain owner source-label review before the final run.
- [ ] Run the fixed release candidate without automatic retries or tuning on final outputs.
- [ ] Require at least 18/20 supported questions correct, all 20 unsupported questions refused, and source-supported text for every non-refusal response.
- [ ] Perform the small predeclared repeatability and retrieved-instruction checks; record all outcomes.
- [ ] Retain per-question evidence, context coverage, latency, errors, judgments and limitations.

See [acceptance details](project-scope.md#local-release-acceptance). A failed final set becomes regression data rather than a set to rerun until passing.

## 5. Local usability and setup acceptance: remaining

- [ ] Complete the actual browser-to-model workflow using the selected release approach.
- [ ] Review keyboard operation, focus, accessible status messages and core responsive layouts; fix demonstrated blockers.
- [ ] Verify runtime unavailable, low-memory readiness, busy and timeout recovery without unsafe stress testing.
- [ ] Verify clean local virtual-environment setup, source regeneration and model setup from documented instructions.
- [ ] Reconcile current documentation and confirm the frozen retrieval checkpoint remains intact.

Existing controlled browser and unit checks are retained; they do not all need to be rebuilt or repeated without a change or unresolved concern.

## 6. Local release delivery: remaining

- [ ] Review the changes and create a reproducible repository release checkpoint.
- [ ] Finalise concise setup, architecture, results and known limitations.
- [ ] Record a short demonstration of supported answers, evidence inspection and appropriate refusal.
- [ ] Owner walkthrough against the definition of done.

Hosting, accounts, arbitrary uploads, chat history, broader sources and new infrastructure are deferred. They are not blockers for finishing this local release.
