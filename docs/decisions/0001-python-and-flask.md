# 0001: Use Python and Flask

Status: Accepted

## Context

The project owner has experience building Flask applications and selected Python for DocLens.

## Decision

Use Flask with an application factory and blueprints. Keep the RAG pipeline independent from HTTP handling. Begin with synchronous routes and CLI-based ingestion.

## Tradeoffs

Flask fits the initial request/response workflow and existing experience. It does not provide automatic request schemas or generated API documentation; add explicit validation when the query endpoint is built. Async views still occupy a worker per request. If sustained concurrency or an async-first architecture becomes a measured requirement, revisit the serving design.

## References

- https://flask.palletsprojects.com/en/stable/patterns/appfactories/
- https://flask.palletsprojects.com/en/stable/async-await/
