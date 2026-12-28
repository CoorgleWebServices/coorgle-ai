# Architecture overview

## Initial architecture

Coorgle AI starts as a modular monolith with separate web and API applications.
Background execution can be scaled independently when needed.

```text
Browser -> Next.js Web -> FastAPI Control Plane
                           |-- Identity and tenancy
                           |-- Model registry and gateway
                           |-- Agent registry and runtime adapters
                           |-- Workflow orchestration
                           |-- Knowledge, memory, governance
                           +-- PostgreSQL + pgvector
                           +-- Redis
                           +-- Object storage (later)
                           +-- Execution workers (later)
```

## Initial technology choices

| Area | Choice |
|---|---|
| Web | Next.js, React, TypeScript |
| API | Python, FastAPI, Pydantic |
| Database | PostgreSQL |
| Vector search | pgvector |
| Cache and queue | Redis |
| Local services | Docker Compose |
| Telemetry | OpenTelemetry |

## Architectural rules

- Carry organisation, workspace, user, and permission context through every execution.
- Enforce access control in the backend.
- Keep provider and agent-framework integrations behind adapters.
- Make execution events versioned and idempotent.
- Run long-lived work in workers, not open HTTP requests.
- Treat model output and retrieved content as untrusted.
- Never let model output grant permissions.
