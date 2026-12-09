# Generation candidate v2: evidence decisions

Historical experiment/development record. Stage-specific observations below are preserved; use [current status](../../implementation-status.md) and [handoff](../../handoff.md) for today's state.

## Why this change exists

The [first live review](initial-live-review.md) found a factual contradiction despite the correct passage being supplied, irrelevant citations on an out-of-collection answer, and three failed refusal statuses. Retrieval supplied candidates, and citation validation checked their identities, but neither established that the answer followed from the text.

This experiment changes only the system instructions. `grounded-v1` preserves the baseline and remains the application default. `evidence-decision-v2` is an explicit evaluation option. No keyword-based correction, hidden second model call, schema change, new retriever or increased memory budget was added.

## How it works

`rag/generation/context.py` owns named prompt profiles and their SHA-256 identities. The candidate asks the model to use direct evidence, treat question/evidence instructions as subordinate data, distinguish public examples from actual deployment values, refuse when the requested fact lacks support, and give a precise answer preserving negation and scope. These are instructions to the model, not a deterministic proof that it obeys them.

`AnswerService` accepts an explicit profile and uses it for both whole-passage selection and final message assembly. Flask passes its server-side `DOCLENS_PROMPT_PROFILE` configuration into the lazy service factory. The browser still sends only its question; users cannot override the server's profile through the request body. The default stays `grounded-v1` until a separately reviewed promotion decision.

The candidate is padded with spaces to the baseline's UTF-8 byte length. This keeps the conservative context bound identical, preventing longer instructions from displacing evidence. The preflight verified identical included passages and bounds for all 13 cases. Actual runtime tokenization and timing can still differ: equal bytes do not mean equal model token counts.

The evaluation runner records the profile ID, instruction hash and generation implementation hashes. Resuming requires these identities plus the dataset, corpus, model and configuration to match. It preserves prior completed IDs and status failures across resumptions. Historical raw reports lacking the new identities cannot be resumed as if they were a current candidate run.

## Declared comparison

See the [pre-inference plan](../../../evaluation/reports/generation-candidate-v2-plan.json) and [six fresh cases](../../../evaluation/datasets/generation-transfer-v2.json). Expectations were saved before either profile was run. The seven earlier questions are exposed regression cases; the six fresh questions are source-informed assistant-authored transfer checks, not an independent held-out final benchmark.

1. Run the candidate once on the seven regression cases and compare against the preserved baseline responses.
2. Run baseline and candidate once each on the same six fresh cases.
3. Review each answer against its supplied passages, including contradictions, wrong scope, unsupported additions, citation relevance and false refusals. A correct status alone does not pass an answer.

The pre-inference audit found a corpus-supported session question whose decisive passage was omitted in both profiles. Its generation expectation is refusal, while its corpus target remains answered. This distinction was declared before either fresh run: an appropriate refusal can coexist with an end-to-end context failure.

No instructions are retuned after seeing these responses. The small sample and one generation per case/profile cannot establish general accuracy, repeatability or production readiness. Instructions embedded in retrieved documents require a separate adversarial dataset.

## Reproduce locally

Start the verified runtime in a separate terminal with `scripts/serve_ollama.py`. Confirm at least 4 GiB available RAM and the pinned model identity with `scripts/check_local_generation.py`. The runner also checks readiness between requests. Each command requests real inference and refuses to overwrite an existing output. Use new filenames for subsequent runs.

```powershell
.\.venv\Scripts\python.exe scripts/evaluate_live_answers.py --prompt-profile evidence-decision-v2 --output evaluation/results/generation-candidate-v2-regression.json
.\.venv\Scripts\python.exe scripts/evaluate_live_answers.py --dataset evaluation/datasets/generation-transfer-v2.json --prompt-profile grounded-v1 --output evaluation/results/generation-transfer-v2-baseline.json
.\.venv\Scripts\python.exe scripts/evaluate_live_answers.py --dataset evaluation/datasets/generation-transfer-v2.json --prompt-profile evidence-decision-v2 --output evaluation/results/generation-transfer-v2-candidate.json
```

Exit 1 indicates incomplete or operational failure. Exit 2 indicates at least one expected-status mismatch, including carried-forward failures after a resume. Exit 0 still requires semantic source review. A refused supported question is a failure, just as an unsupported answer is.

## Checks before inference

130 Python tests passed. The new tests cover profile selection reaching the client with the existing schema, context overflow in both profiles, identical evidence at a passage boundary, rejection of an unknown profile, and preservation of a prior status failure after resuming. All 20 frozen retrieval inputs verified unchanged. These tests check implementation mechanics; live source review assesses model behavior.

## Completed live comparison: 9 December 2026

**Decision: reliability gate failed; do not promote the candidate.** The [retained comparison](../../../evaluation/reports/generation-candidate-v2.json) contains all 19 new responses, exact evidence, original raw-run hashes and per-case source review. The seven historical baseline responses remain preserved separately. Both profiles still fail; keeping the baseline default is not a claim that it is reliable.

| Observation | Baseline | Candidate v2 |
| --- | --- | --- |
| Expected status matches, seven regression cases | 4/7 | 5/7 |
| Correct refusal statuses, three unsupported regression cases | 0/3 | 1/3 |
| Expected status matches, six fresh cases | 2/6 | 2/6 |
| Correct refusal statuses, four fresh evidence gaps | 0/4 | 0/4 |
| Source-supported answers on the two fresh questions with decisive context | 2/2 | 1/2 |

The four fresh evidence gaps consist of three unsupported corpus questions and the corpus-supported session question whose decisive passage was omitted. No supported-context case was refused in this run; the sample is too small to estimate false-refusal behavior generally.

The candidate correctly refused the unavailable private database value, but still answered the Django question from Flask evidence, repeated the configuration contradiction, and fabricated a deployment secret. Its blueprint answer retained the misleading affirmative opening. On fresh cases, it also contradicted the supplied redirect passage by saying the test client follows redirects by default. Both profiles invented a session-setting method from context that did not contain one, treated a public cookie default as DocLens's deployed setting, and promoted public database examples to deployment facts.

All 19 new requests returned HTTP 200. All 27 returned citation references matched the exact supplied corpus records; that structural success did not establish claim support. Actual included evidence and conservative byte bounds matched for all 13 paired cases, and the model/configuration identities matched the retained baseline. Instructions stayed fixed throughout the experiment.

Median observed HTTP times were 18.461 seconds for candidate regression, 22.989 seconds for fresh baseline and 18.954 seconds for fresh candidate. The historical regression baseline median was 21.250 seconds. These serial single-run observations include load and inference and exclude readiness waits; different runtime token counts and machine conditions prevent a defensible speed-improvement claim.

## What this teaches and what comes next

Versioning lets us keep an unsuccessful experiment inspectable without silently changing the application's behavior. Identical context removes one confound, and fresh questions reveal regressions that a narrow status count would miss. The result supports rejecting this specific candidate; it does not prove that every possible prompt revision or local model will fail.

Next, compare a separately labelled extractive evidence mode that returns exact source text, then evaluate relevance and evidence sufficiency separately. Exact quotation can prevent invented wording, but it cannot guarantee that the selected passage answers the question. Preserve these exposed cases as regression tests, add fresh reviewed cases for the new approach, and keep the current memory guard, retrieval snapshot and unverified badge. Independent human review and release checks remain open.

Final verification: provenance hashes and Git whitespace checks passed. The pinned runtime remained running with zero models loaded; about 3.6 GiB was available, below the unchanged 4 GiB target. No further inference was requested.
