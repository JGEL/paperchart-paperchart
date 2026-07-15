# Architecture

PaperChart begins as a monorepo with independently deployable frontend and backend services.

## Boundaries

- `frontend`: user workflows and interactive validation.
- `backend`: API, persistence, extraction orchestration, and exports.
- `db`: durable relational metadata and normalized results.
- `redis`: transient job coordination and caching.

The extraction and AI layers will use interfaces so implementations can be replaced without changing the core domain model.
