---
status: partial
phase: 03-local-semantic-hidden-connections
source: [03-VERIFICATION.md]
started: 2026-04-23T14:13:50Z
updated: 2026-04-23T14:13:50Z
---

## Current Test

[awaiting human testing]

## Tests

### 1. Local compose smoke: Semantic Search returns ranked results
expected: With `docker compose up` and embed-server running, Semantic Search returns a non-empty ranked list for a typical query, with each row containing slug/title/similarity (and tags when present).
result: [pending]

### 2. Local compose smoke: Hidden Connections returns results (or empty) without errors
expected: After selecting a note in Browse, Hidden Connections returns results (or an empty set) without hard errors; results are rendered.
result: [pending]

### 3. Embed-server soft failure UX
expected: If embed-server is offline/cold-starting (503/504), Semantic/Hidden show an empty results set and a dismissible warning banner; Browse remains usable.
result: [pending]

## Summary

total: 3
passed: 0
issues: 0
pending: 3
skipped: 0
blocked: 0

## Gaps

