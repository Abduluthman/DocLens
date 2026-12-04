# Local baseline checkpoint

## What Step 1 establishes

The project is a local Git repository on `main`. The initial commit and annotated tag `retrieval-v1-baseline` preserve the retrieval implementation before local answer generation is added. The existing configured Git author identity is used; global Git configuration is not changed. No remote repository is configured or pushed by this step.

Git records source history. The evaluation freeze independently records the exact files and packages used for the retrieval experiment. A Git commit enables restoring source; hashes alone only detect changes.

## What belongs in the checkpoint

Application source, tests, scripts, project configuration, documentation, source/model manifests, evaluation questions, the pre-evaluation freeze, and the retained held-out report are tracked. `.env.example` contains configuration guidance, not credentials.

`.venv/`, `.models/`, `.build-tmp/`, Python caches, actual `.env` files, downloaded raw documents, generated passages, indexes, and generated evaluation outputs stay ignored. The reviewed report under `evaluation/reports/` is retained even though scratch outputs under `evaluation/results/` are ignored.

`.gitattributes` disables text normalization to preserve file bytes. This is intentional: automatic CRLF/LF changes would invalidate the exact hashes in the existing frozen experiment. Git whitespace checks are configured to recognize CRLF endings as intentional, not trailing spaces. The staged blob bytes for tracked frozen files are checked against their recorded hashes before committing.

## Inspect the checkpoint

From the project folder:

```powershell
git status --short
git log -1 --oneline
git show --stat retrieval-v1-baseline
git diff retrieval-v1-baseline
```

`git status` shows uncommitted work. A commit records a snapshot of staged files. The annotated tag gives this milestone a stable name. A tag is a local reference and is not a remote backup or published release.

If a restricted execution environment fails on Git parent-directory discovery, invoke the installed Git binary through a process with `GIT_DIR` set to this project's `.git` directory and `GIT_WORK_TREE` set to the project path. That workaround is scoped to that process; ordinary terminal Git commands can use normal repository discovery.

## Starting again from a fresh checkout

The Git snapshot does not contain the local Python environment, model weights, or generated passages. Follow README setup, the pinned corpus downloader, passage extraction, and the model download instructions to recreate those assets. The historical freeze also requires its recorded package versions; regenerating an artifact with different bytes should trigger review rather than silently changing the historical hashes.

## Next workstream

The owner selected **local answer generation**. This checkpoint precedes model/backend selection and generation implementation. MiniLM remains an embedding model for retrieval; it is not the model that will write answers. A separate locally executed generative model will be selected next.
