# ADR 0003: Scientific traceability is mandatory

- Status: Accepted
- Date: 2026-07-15

## Context

Automated extraction and AI can misinterpret scientific text. A graph without provenance cannot be safely audited or reproduced.

## Decision

Every extracted or generated scientific value must preserve provenance sufficient to locate its source, including the document, page, region or fragment, extraction method, and confidence where applicable. User edits must be recorded separately from extracted values.

## Consequences

- The data model must store provenance rather than only scalar values.
- The UI must expose source evidence during review.
- Values without evidence must be clearly marked as user-provided or estimated.
