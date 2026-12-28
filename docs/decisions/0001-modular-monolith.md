# ADR 0001: Start with a modular monolith

- Status: Accepted
- Date: 2026-12-28

## Context

The platform has multiple domains, but the initial team and deployment footprint are small. Premature microservices would add operational and consistency costs before boundaries are proven.

## Decision

Start with a modular monolith, enforce package boundaries, and introduce independently scalable workers when needed.

## Consequences

This simplifies early development and transactions. Module boundaries must be maintained, and long-running work must not run inside API requests.
