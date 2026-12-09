# Version control and repository hygiene

## Repository and checkpoints

The repository's origin is [Abduluthman/DocLens](https://github.com/Abduluthman/DocLens), with work on main. The annotated `retrieval-v1-baseline` tag preserves the retrieval implementation before generation. A source commit and an evaluation freeze serve different purposes: commits restore source history; the freeze records exact experimental inputs/packages.

Use these from the project root to inspect the actual checkout and published state:

```powershell
git status --short
git log -1 --oneline
git remote -v
git show --stat retrieval-v1-baseline
```

The handoff does not embed its own commit SHA, which would be self-referential. Inspect the actual Git checkpoint and compare origin/main after fetching. Never force-push, reset or clean local work just to match an assumed handoff state.

## Tracked and local-only files

Track application source, tests, scripts, current documentation, decision records, source/model manifests, reviewed datasets/reports, the frozen experiment and the approved design kit with its licences/history. The small design subset inside Flask static assets is an intentional packaging copy; update it through the sync script.

Virtual environments, model/runtime binaries, downloaded raw sources, generated passages/indexes, private env files, build output, local QA output and scratch evaluation results remain ignored. `.env.example` is guidance, not a credential store. A fresh clone must recreate local assets from the setup instructions.

Reports may contain public Flask example SECRET_KEY/database values as evidence; those are not actual deployment credentials. Retain the exact source evidence and hashes. Do not add real credentials, private keys or local auth files to Git. Third-party font/icon/source notices remain with their assets.

## Preserve frozen bytes

The original 20-file retrieval snapshot is [retrieval-v1.json](../../evaluation/frozen/retrieval-v1.json). It includes pyproject.toml, retrieval code/configuration and generated passage data. `.gitattributes` intentionally disables text normalization; ordinary CRLF/LF conversion could invalidate hashes. Preserve exact bytes and the original freeze rather than replacing hashes after drift.

Before a checkpoint, verify the current freeze and, for its tracked inputs, compare staged blobs to recorded hashes. Generated passage data remains ignored and is verified locally after regeneration. Do not demand that every historical generation implementation hash equal today's code: those records describe their original runs.

## Documentation and generated records

Use [the documentation index](../README.md). Current scope/status/roadmap/handoff are distinct from experiments. The documentation reorganisation preserves datasets, JSON experiment reports, model/source pins and frozen bytes. Original ignored raw paths can be absent in a fresh clone because structured observations are embedded in the retained reports.

A local documentation backup used during cleanup is under ignored `.build-tmp/`; it is not part of the repository. Git records the published moves and edits, so no duplicate redirect pages are needed for every old document name. Internal links are checked with `scripts/check_docs.py`.

If restricted tooling cannot discover the repository, the installed Git executable can be invoked in a process with GIT_DIR set to the repository's .git path and GIT_WORK_TREE to the root. This is a per-process workaround; do not change global identity/configuration or expose credential material.

Upstream font OFL notices retain their original trailing spaces. Narrow whitespace attributes exempt only those source/runtime notice files from blank-at-eol checks; source code and ordinary documentation retain the normal checks.
