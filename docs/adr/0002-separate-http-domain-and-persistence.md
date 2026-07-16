# ADR 0002: Separate HTTP, domain, and persistence concerns

- Status: Accepted
- Date: 2026-07-15

## Context

Scientific extraction workflows will grow beyond simple HTTP handlers. Mixing validation, storage, and domain rules inside FastAPI endpoints would make testing and reuse difficult.

## Decision

Use explicit boundaries:

- API modules translate HTTP requests and responses.
- Services coordinate application use cases.
- Repositories encapsulate persistence.
- Domain models express scientific and workflow concepts without depending on FastAPI.

## Consequences

The initial structure is slightly more verbose, but business logic becomes independently testable and reusable by a future CLI or SDK.
