# 0002: Use pinned local MiniLM embeddings as the first semantic baseline

Status: Accepted for initial measurement, not selected as the final winning retriever.

## Context

DocLens has 55 source-linked passages and a frozen BM25 baseline. We need a semantic comparison on tuning questions while preserving the held-out split.

## Decision

Use sentence-transformers/all-MiniLM-L6-v2 on CPU, pinned by repository revision in `docs/models/minilm.json`. Verify model downloads and load locally with network-disabled Hugging Face settings. Add ML dependencies as an optional project extra.

Embed overlapping tokenizer windows for long inputs, preserve original passage IDs, and score each passage by its best window cosine similarity. Use exact vector comparison and a fingerprinted NumPy cache rather than a database at this corpus size. Keep BM25 unchanged.

## Tradeoffs

Local inference avoids per-query service charges and API credentials, but the one-time CPU backend and scientific Python dependencies are substantially larger and slower to install than Flask. This model is general-purpose; documentation code and API names may still favor keyword search. Window maximum scoring can favor longer passages and does not establish complete answer support.

No fine-tuning or generated answers are included. Model similarity does not provide an answerability probability. Measure both systems on tuning, document regressions, and decide whether to retain one or combine them before opening held-out results.

## References

- https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
- https://sbert.net/docs/sentence_transformer/usage/semantic_textual_similarity.html
