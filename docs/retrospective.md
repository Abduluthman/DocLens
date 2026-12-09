# Project retrospective

Consolidated 9 December 2026. This is a record of implementation, experiments and learning, not release acceptance. See [handoff](handoff.md) for continuation and [scope](project-scope.md) for the finish line.

## What we built

DocLens now has a Python/Flask factory, a connected browser workspace, a read-only collection page and a strict question API. Five pinned Flask 3.1.2 documents produce 55 passages with preserved text, headings, source links, release and stable identity. BM25 is the default; semantic and hybrid comparisons remain available as research artifacts.

A project-local Ollama runtime and qwen3:1.7b model are installed and identity-checked. Inference is local, CPU-based and guarded by memory/context/output limits. The answering boundary supports generated prose and experimental exact-excerpt strategies, with strict reference/selection parsers. The browser renders literal text, validates citations, and checks exact excerpt offsets when present.

A versioned design kit was created/refined and its small runtime subset adopted into Flask. The application has no frontend framework/build requirement. The kit's prototype and historical design evidence remain distinct from the connected application. Source fonts, third-party notices and editable design assets are retained.

## Experiment history and outcomes

| Work | Evidence | What worked | What did not establish acceptance |
| --- | --- | --- | --- |
| Retrieval | 30 questions; frozen 20/10 split | Repeatable BM25/MiniLM/RRF comparison, traceable sources | Related matches also returned for unsupported questions; labels need independent review |
| Initial local answering | 7 real HTTP requests | Runtime/API integration and source mapping | Supported contradiction, misleading blueprint answer, 0/3 required refusals |
| Prompt candidate v2 | 19 new real HTTP requests | One exposed refusal improved; equal-context comparison preserved | Contradictions, unsupported answers and a fresh redirect-default regression |
| Extractive selection | 19 real HTTP requests | 19/19 source slices exact; 10/10 supported selections relevant on the selected set | 0/9 unsupported questions refused; correct text could be irrelevant |
| Instruction controls | 2 direct local calls | Both fixed outputs followed; no clear role-boundary defect found | Simple controls do not prove semantic reliability |
| Bounded sufficiency cycle | 16 real HTTP requests | Both strategies refused 4/4 unsupported development cases | Joint decision answered 2/4 supported; quote gate answered 3/4; neither passed |

There are 61 real HTTP requests across the four retained answering rounds, plus two separately identified instruction controls. This count excludes earlier setup/smoke observations, and questions recur across rounds. It is not 61 independent held-out questions. The final fresh 40-question release set has not been consumed.

On eight historically held-out supported retrieval questions, BM25 recall@5 was 0.875; semantic/hybrid recall@5 was 1.000, with hybrid MRR@5 0.917. The sample is small, the split is now exposed, and these are retrieval results rather than answer accuracy. BM25 remained the predeclared default; the result did not justify silently retuning on that holdout.

The [experiment index](experiments/README.md) and [retained reports](../evaluation/README.md) provide complete procedures, per-case responses, context snapshots, hashes and limitations.

## What worked well

- Version-pinned sources, exact text and source URLs make evidence inspectable and errors diagnosable.
- Separate HTTP, retrieval, generation-client and parsing boundaries let us compare answering approaches without rebuilding the interface.
- Lazy service creation keeps page loads and unit checks independent of model loading. A per-app lock prevents simultaneous local requests in the single-user workflow.
- Strict JSON/reference contracts reject malformed output, invented source IDs, duplicate fields and inconsistent response shapes. Operational failures remain errors rather than false evidence refusals.
- Exact server-side slicing guarantees displayed excerpt wording comes from the selected source. Browser code-point checks preserve that guarantee with Unicode text.
- Declaring expectations and retaining failed outputs prevented rerunning until a favourable answer appeared. Context snapshots distinguished omitted evidence from a model rejecting evidence it actually received.
- The resource guard paused real runs when RAM was low; matching-identity continuations preserved earlier reports. No guard bypass or budget increase was used to force a run through.
- The design kit supplied coherent assets/tokens and a lightweight UI. Controlled browser checks tested interaction and literal rendering separately from live-model quality.

## What failed or remains unproven

Generated prose could contradict a decisive supplied passage. The model confused uppercase configuration keys with lowercase Boolean values and sometimes opened a blueprint answer with a misleading Yes. Real citations did not prevent unrelated Django/FastAPI advice or public examples promoted into deployment facts.

Extraction removed invented answer wording but still selected unrelated paragraphs when no answer existed. Later sufficiency strategies solved four exposed unsupported cases while refusing supported facts that were present. A model that declines too much is also not a usable assistant. The quote gate's 7/8 total does not pass its declared 4/4-supported plus 4/4-unsupported screen.

The latest internal evidence explanations sometimes end at their 240-character schema bound or contain inaccurate statements. They are not displayed as answers and are not trusted as proof. Complete JSON finished normally; these fragments are distinct from a truncated model response. No instruction was changed after the fixed screens.

The small datasets were assistant-authored/source-reviewed. The owner explicitly delegated development judgments; that does not make them independent human review. Single outputs, controlled browser replays and passing unit tests cannot establish general accuracy, repeatability, full accessibility or release readiness.

## Lessons to carry forward

1. **Structure, provenance, relevance and sufficiency are different checks.** Valid JSON, an existing source ID and an exact quotation can all pass while the response is wrong for the question.
2. **Retrieval supplies candidates, not permission to answer.** Public defaults versus actual deployment values can retrieve the same text and require different decisions.
3. **Balance refusal and usefulness.** Measure unsupported answers and false refusals separately; an always-refusing system is not success.
4. **Inspect the actual context.** One session-method failure involved an omitted supporting passage; later false refusals had decisive text present. Their remedies are different.
5. **Instructions are hypotheses.** Basic instruction controls passed, but semantic decisions still failed. Do not conclude every model or prompt must fail, and do not assume one more instruction will solve it.
6. **Preserve the baseline before changing anything.** Keep code/config/data hashes, raw failures and the frozen retrieval snapshot. Exposed test sets become regression data.
7. **Use bounded experiments and stop conditions.** Both declared strategy slots are consumed. A model-constraint review is now explicit, rather than a hidden third prompt experiment.
8. **Operational state is part of usability.** A temporary runtime check stops its owned server; the browser needs a persistent active runtime. A loaded page or health endpoint is not generation readiness.
9. **Memory snapshots expire.** keep_alive=0 requests release but release is asynchronous. Recheck identity, loaded models and available RAM before further inference; artifact size is not total runtime RAM.
10. **Current documentation and historical evidence need separate homes.** The old flat/append-only structure mixed proposed, implemented and tested states. Current entry points now lead to historical experiments without erasing them.

## Current technical constraints

The selected runtime is Ollama 0.40.21; the active model is qwen3:1.7b, Q4_K_M. Exact installed pins are in `models/generation-local.json`. Settings remain CPU-only, four threads, 4096 context, 384 output tokens, temperature zero, seed 42, keep_alive=0 and a 180-second runtime timeout. The available-memory target is 4 GiB; it is a project guard, not a vendor fit guarantee. No model replacement or cloud service has been activated.

The raw adapter uses explicit ChatML roles and an empty non-thinking prefix. Installed template metadata and fixed controls are retained; compatibility with a different model must be checked rather than inferred from a family-name prefix.

## Verification and remaining limits

The latest implementation checkpoint has 169 Python tests and seven Node contract tests passing. Controlled browser runs cover workspace/source inspection, errors, excerpt identity and altered-text rejection. Earlier wheel staging verified nested runtime assets, not a clean-machine installation. All 20 frozen retrieval inputs remain unchanged.

Remaining release work includes a viable answering candidate, fresh final evaluation with the required review, actual browser-to-model acceptance, core human accessibility/usability review, clean local setup, repository release checkpoint and demo. The [roadmap](roadmap.md) tracks these tasks. Broader sources, uploads, accounts, chat history, hosting and new infrastructure remain deferred.

## Decision at hand

Keep the small application scope. The proposed next step is one controlled assessment of qwen3:4b-instruct on the existing computer, subject to resource and adapter checks. It is a registry option, not a measured quality winner, and has not been downloaded or installed. See [proposed decision 0007](decisions/0007-local-model-constraint-review.md). No candidate has earned promotion and no release-quality claim is made.
