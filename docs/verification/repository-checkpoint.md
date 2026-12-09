# Repository consolidation checkpoint

Date: 9 December 2026. This record belongs to the Git commit containing it; inspect git log/rev-parse for its actual identity. It is a source checkpoint, not release-quality acceptance.

## Documentation and organisation

Current entry points are scope, status, roadmap, architecture, retrospective and handoff. Operating guides are under docs/guides; historical retrieval/answering walkthroughs under docs/experiments; decisions and pinned configuration retain their established directories. Hardware observation and browser verification records have descriptive locations. Internal links were updated without leaving duplicate current-guide copies at the old paths.

The root README and script/evaluation indexes were consolidated rather than extended with more stage-specific appendices. Historical stage notes are labelled. A reusable offline check_docs.py checks local Markdown targets/anchors. The handoff records defaults, failed strategies, dataset exposure, delegated development review, remaining gates and the proposed next model assessment.

## Preserved evidence

The 28 existing protected JSON datasets/reports/configuration records and pyproject.toml bytes matched the pre-cleanup snapshot. The 20-file retrieval freeze verifies unchanged. Source/model pins, report IDs, dataset locations and raw observation payloads were not rewritten. No model inference, replacement download, default promotion or resource-setting change was performed for this cleanup.

The design-kit authoring assets, notices and before/after history are retained. Its adoption-guide paths were updated and its manifest/package regenerated and verified: 139 packaged files including the manifest. The runtime design copy is intentionally separate for Flask packaging. Scratch output, runtime/model binaries, environments and generated data remain ignored.

## Checks performed

- 169 Python tests passed.
- Seven Node response-contract tests passed.
- Offline documentation local-target/anchor checks passed.
- Design checks passed: 54 contrast pairs, three HTML documents, CSS/UTF-8 references and 27 SVGs. This is not full accessibility conformance.
- Protected-record hashes and the original retrieval freeze passed.
- Publication inventory scan found no private credential filenames or known credential-pattern matches; values were not printed. This is a bounded scan, not a universal secret-detection guarantee.
- Publication candidate inventory had no individual file above 10 MiB.

Staged frozen blobs and whitespace are checked before committing. Publication targets the existing origin/main without force. The final push outcome and commit link are reported in the accompanying chat; verify remote state before assuming a later checkout is identical.

## Still unfinished

Neither of the two answering strategies passed its development screen; no candidate is nominated. The proposed 4B model is not installed/tested and the final 40-question set is untouched. Clean local setup, actual selected-candidate browser/model acceptance, human usability/accessibility review and release demo remain open. Continue from [handoff](../handoff.md), not by reopening an exhausted prompt loop.

The staged whitespace review identified trailing spaces in four upstream OFL notices. Their bytes were preserved with narrowly scoped font-notice attributes; other files retain normal whitespace checks.
