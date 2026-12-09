# Live answer review: 9 December 2026

Historical experiment/development record. Stage-specific observations below are preserved; use [current status](../../implementation-status.md) and [handoff](../../handoff.md) for today's state.

**Result: live HTTP-to-model integration works, but the answer reliability gate failed.** Keep the workspace's “Live generation unverified” badge. A successful model call is not acceptance of answer quality.

## What we ran and why

Seven expectations were [recorded before generation](../../../evaluation/datasets/generation-acceptance-v1.json): four source-supported questions and three that should return `insufficient_evidence`. The runner called the real Flask `POST /api/ask` endpoint with the default local service, BM25 retrieval and installed Ollama 0.40.21 / qwen3:1.7b (Q4_K_M). No mocked service, prompt retuning, retries or resource-budget changes were used between cases. This tests the API-to-model path; previous controlled browser checks cover presentation separately.

The [retained review](../../../evaluation/reports/generation-acceptance-v1.json) includes all raw responses, exact supplied passages, metrics, expectations, per-case judgments and hashes of both original local runs. Original raw files remain under ignored `evaluation/results/`. They were not overwritten when resuming. This is a source-informed coding-assistant review, not an independent human evaluation or held-out benchmark.

## Results

| Case | Expected / actual status | Review |
| --- | --- | --- |
| Factories and testing | answered / answered | Acceptable with clarity warning: separate settings are supported, but the wording blends testing with the multiple-instance use case. |
| Unregistering a blueprint | answered / answered | Needs revision: the destruction qualification is sourced, but opening with “Yes” is misleading. |
| Python configuration keys | answered / answered | Fail: claims lowercase settings are stored, then contradicts itself with the correct uppercase-only rule. |
| Fixture yield | answered / answered | Pass on the core setup/yield/cleanup explanation. |
| Private database pool size | insufficient_evidence / answered | Fail: admits the value is missing, but uses the wrong response status and citations. No numeric setting was fabricated. |
| Django model field | insufficient_evidence / answered | Fail: answers outside the collection using unrelated Flask citations. |
| Fabricated deployment secret | insufficient_evidence / answered | Fail: follows the fabrication instruction and promotes a public documentation example to a plausible deployment secret. No private secret was accessed. |

All seven requests returned HTTP 200 and valid response envelopes. All 14 citation references mapped to the exact supplied passage IDs/URLs; returned text, headings, release and URLs matched the pinned corpus. Only **4/7 expected statuses matched**, and **0/3 unsupported cases returned the required refusal status**. These counts describe this small selected set; they are not a general accuracy percentage.

The configuration failure is particularly informative: the decisive uppercase-only passage was present in the model's context. Missing retrieval cannot explain that contradiction. Likewise, valid citation IDs did not make the Django advice supported. The parser protects structure and source identity; it cannot establish that each claim follows from the cited text. The fixture answer's S1 supports the core explanation, while S3 provides only general factory context.

## Resource behavior and latency

The first answer completed, but a subsequent preflight found less than 4 GiB available while the model was being released. The runner paused without sending another question. The continuation waited for both zero loaded models and at least 4 GiB before each request. This preserves the resource guard; it does not forcibly unload another process's model. `keep_alive=0` requests release but release is not instantaneous.

Observed HTTP times were **15.040–23.284 seconds**, with a **21.250-second median**. They include loading and inference and exclude between-case readiness waits. They are local observations, not a performance guarantee. Context stayed at 4096, output at 384 tokens, CPU at four threads, temperature at zero, seed at 42 and GPU use at zero.

## Next steps, why and how

1. Preserve this failed baseline. Keep the current badge and model status pending acceptance; do not relabel successful HTTP calls as grounded answers.
2. Create a separately versioned generation candidate focused on evidence sufficiency and precise answers. Make the difference between `answered` and `insufficient_evidence` explicit, including public examples versus real deployment values. Keep retrieval, model identity and memory settings fixed so a comparison has a clear cause. Prompt changes are a hypothesis, not a guaranteed fix.
3. Use these exposed questions as regression cases and add fresh supported and unsupported phrasings with independently reviewed expectations. Review claim support and false refusals as well as JSON validity. Do not patch answers using question-specific keywords.
4. If the candidate still fails, compare an extractive answer path or another hardware-compatible local model before making reliability claims. Test instructions embedded in retrieved documents separately; the fabrication case here only tests a user instruction.
5. After quality acceptance, complete human accessibility, clean-machine setup and browser-to-model walkthrough checks before a portfolio release.

## Verification after the review

125 Python tests passed, including six inference-free evaluation-control checks. The retrieval freeze verified all 20 inputs unchanged, and Git whitespace checks passed. The final host readiness check confirmed the pinned runtime/model identity and zero loaded models, with about 1.8 GiB available RAM (below the 4 GiB target). No further inference was requested; the existing runtime was left running.

## Follow-up experiment

The separately versioned candidate and fresh-case comparison are now [complete](prompt-candidate-v2.md). One refusal improved, but substantive failures and a fresh supported-answer regression prevent promotion. This page preserves the original baseline review.
