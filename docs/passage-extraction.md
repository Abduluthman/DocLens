# Learning stage: from source files to passages

## What changed

`src/doclens/rag/ingestion/passages.py` extracts passages; `scripts/extract_passages.py` runs it against the pinned corpus. The current output contains 55 passages across five documents. The license is excluded from retrieval content, but retained with the originals.

Run from the project root:

```powershell
.\.venv\Scripts\python.exe scripts/extract_passages.py
.\.venv\Scripts\python.exe -m pytest -q
```

Output: `data/processed/flask-passages.jsonl`. JSONL stores one JSON object per line, so records can be streamed later without loading an entire file.

## Why and how

1. Verify each document against its manifest SHA-256 before processing. This prevents silent changes to our evaluation sources.
2. Detect unindented, underlined headings and track their hierarchy. Each passage records its heading path rather than repeating headings in the body.
3. Find paragraph boundaries at blank lines followed by unindented content. Keep indented examples with their introductory paragraph or directive, including blank lines inside code.
4. Combine blocks toward a **soft target of 1,600 characters**. This is an initial engineering choice, not a measured optimum or a token limit. An oversized indivisible block stays intact. We will revisit size after evaluating retrieval.
5. Record original 1-based line spans and immutable source URLs with line anchors. Passage text remains an exact slice of the original source after newline normalization and removal of blank edge lines.
6. Hash the extractor version, commit, document ID, line range, and text for a stable passage ID. Identical extraction gives identical IDs. Edits or changed boundaries can change IDs; regenerate and review evidence labels after those changes.
7. Write the complete output to a temporary file, then replace the old output. A source validation failure leaves the previous successful output intact.

## Starter questions

`evaluation/datasets/starter-questions.jsonl` has five supported questions with reference answers, evidence anchors, and actual passage IDs. Two other questions ask about private DocLens deployment settings absent from the corpus. Their expected outcome is insufficient evidence, rather than a fabricated configuration value.

These seven questions are **tuning examples**, not a held-out benchmark. They cover only a few topics. We still need the planned 30-question reviewed dataset and an independently reserved held-out subset before making quality claims.

## What was verified

- All 55 passage bodies match their recorded source line spans.
- All nonblank source content outside recognized heading lines is covered.
- Each of the five supported question anchors occurs in its referenced passage.
- Focused tests exercise code integrity, nested headings, deterministic IDs, license exclusion, and source checksum failure without overwriting an existing output.

These checks establish source traceability, not retrieval accuracy or generated-answer quality. Overlapping answer sources may exist beyond the single labeled passage per starter question.

## Limitations

This is a small source-preserving splitter, not a complete reStructuredText/Sphinx parser. It retains roles, links, comments, and directives. It supports the unindented underline-style headings observed in this collection; overline-style headings and arbitrary RST extensions are outside its scope. Metadata helps us retain context, but we may later need AST-based parsing if markup harms retrieval. No rendered HTML or cleaned prose is produced yet.

## Explore it

Open the JSONL output and find a passage whose `headings` include `Basic Factories`. Compare its text to the source URL. Then open question q01 and follow its `relevant_passage_ids` to the passage that supports the reference answer. Ask yourself whether a reader could answer using that passage alone.

## Next step

Build a keyword retrieval baseline over these passages and measure whether the supported passage appears in the first few results. This creates a transparent comparison before selecting an embedding model and adding semantic search. Search returns evidence; answer generation comes afterward.
