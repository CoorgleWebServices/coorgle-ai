# ADR 0001: One product with deployment profiles and capability detection

- Status: Accepted
- Date: 2026-12-28

## Context

Coorgle AI must serve both constrained shared-hosting deployments and full VPS
or managed installations. A single fixed infrastructure stack would exclude
shared hosting, while separate product forks would create divergent behavior
and maintenance overhead.

## Decision

Maintain one product and API contract with shared, vps, and managed deployment
profiles and runtime capability detection. Profiles are intent; capabilities
are derived from actual configuration and later health checks.

Keep PostgreSQL as the preferred full-platform database, but design persistence
behind repository interfaces and plan MySQL/MariaDB support for shared hosting.
Use a database-backed queue as a lightweight option and Redis when available.
Long-running execution requires workers and is not promised on ordinary shared
hosting. The web frontend should support static deployment.

Keep the current FastAPI implementation for the first development iteration.
Do not add a second PHP backend until a runtime feasibility spike demonstrates
that a supported shared-hosting target cannot run the Python API and the team
has explicitly accepted the cost of maintaining another backend.

## Consequences

- Feature availability is capability-driven and enforced server-side.
- Shared hosting is supported only when its runtime passes preflight checks.
- Some advanced features will be unavailable on constrained plans.
- Database-specific behavior must stay behind persistence adapters.
- The existing Python 3.11+ requirement remains explicit; Python 3.9 hosts are
  not compatible with the API starter as currently configured.
