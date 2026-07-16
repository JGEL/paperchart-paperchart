# ADR 0001: Use a monorepo

- Status: Accepted
- Date: 2026-07-15

## Context

PaperChart includes a web client, API, scientific extraction components, documentation, and shared development infrastructure. During early development these parts change together frequently.

## Decision

Keep backend, frontend, documentation, examples, and deployment configuration in one repository. Preserve clear module boundaries so packages can be extracted later without redesigning their public interfaces.

## Consequences

- Cross-stack changes can be reviewed and tested together.
- A single CI workflow validates the whole product.
- Repository tooling must avoid unnecessary coupling between modules.
