# Documentation index

## Start here

| Need | Read |
| --- | --- |
| Resume development | [Handoff](handoff.md) |
| Understand successes, failures and lessons | [Retrospective](retrospective.md) |
| Know the product boundary and acceptance criteria | [Project scope](project-scope.md) |
| Know what is implemented versus accepted | [Implementation status](implementation-status.md) |
| Know the remaining milestones | [Roadmap](roadmap.md) |
| Understand component responsibilities | [Architecture](architecture.md) |

## Operating and implementation guides

- [Local runtime and generation service](guides/local-generation-service.md)
- [Browser workspace](guides/browser-workspace.md)
- [Flask API](guides/flask-api.md)
- [Answer contracts](guides/answer-contract.md)
- [Passage extraction](guides/passage-extraction.md)
- [Learning notes](guides/learning-notes.md)
- [Version control and repository hygiene](guides/version-control.md)

## Evidence, configuration and history

- [Experiment index](experiments/README.md): retrieval and answering walkthroughs, including failed approaches.
- [Evaluation index](../evaluation/README.md): datasets, preserved reports and generation-versus-retrieval distinctions.
- [Decision records](decisions/README.md): accepted choices and proposed changes; proposed is not implemented.
- [Corpus provenance](corpus/README.md) and [pinned source manifest](corpus/flask.json).
- `models/`: stable runtime/model configuration and checksums used by code and historical manifests. These paths are deliberately retained.
- [Historical hardware observation](reference/hardware-profile-2026-12-04.json): a dated observation, not current readiness.
- [Browser verification record](verification/workspace-browser-checks.json): controlled HTTP/browser evidence, not live answer-quality acceptance.
- [Repository consolidation checkpoint](verification/repository-checkpoint.md): organisation, preservation and publication checks.
- [Design kit](../design-kit/README.md): authoritative design source, licences, assets and design-specific evidence.

## Maintenance rules

Current product decisions belong in scope, current implementation in status, remaining tasks in roadmap, and resumption details in handoff. Use the retrospective for consolidated learning; retain detailed experiments rather than copying their full results into every entry point.

Use descriptive kebab-case document names, numbered decision records and versioned experiment IDs. Keep immutable datasets/reports/freeze files at their recorded paths. Historical walkthroughs are labelled as such; read current status before treating a stage note as today's behavior. Generated local QA, weights, caches and scratch results do not belong in the published source tree.
