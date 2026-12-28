# Deployment profiles and capability detection

Coorgle AI is one product with multiple deployment profiles, not separate
product forks. A profile expresses the operator's intended environment.
The application must detect configured capabilities independently and must
never assume that a feature is available merely because a profile was chosen.

## Profiles

| Profile | Intended environment | Design target |
|---|---|---|
| Shared | cPanel/shared hosting or constrained application hosting | Small web/API footprint, MySQL or MariaDB, remote model APIs, database-backed short jobs, cron when available |
| VPS | User-managed virtual server | Full API, PostgreSQL, optional Redis, workers, local model endpoints, durable workflows |
| Managed | Coorgle-hosted or cloud deployment | Horizontally scalable control plane and execution plane, managed database/queue/object storage |

These are deployment targets, not guarantees. Hosting providers impose different
runtime versions, process limits, request timeouts, cron policies, and outbound
network rules. Installation must run preflight checks and explain missing
requirements before enabling a feature.

## Capability contract

The API exposes a stable capability map. Initial keys:

- database.mysql, database.postgresql
- queue.database, queue.redis
- models.remote, models.local
- agents.basic, agents.advanced
- workflows.basic, workflows.durable
- storage.local, storage.s3

The frontend uses this map to hide or explain unavailable actions. The backend
must enforce the same capability checks; UI visibility is not authorization.

Advanced agents and durable workflows require both a usable queue and enabled
background workers. A database-backed queue is the lightweight fallback, but
shared-hosting execution is limited by provider timeouts and cron frequency.
Long-running work must not run inside a normal web request.

## Database portability

The application must not couple domain logic to PostgreSQL-specific SQL.
The persistence layer will use explicit repository interfaces and migrations
for supported engines. MySQL/MariaDB is the shared-hosting baseline; PostgreSQL
is the preferred VPS/managed baseline and enables PostgreSQL-specific extensions
such as pgvector.

Do not silently emulate pgvector with an ad-hoc vector implementation. On
constrained deployments, knowledge retrieval can use a configured external
vector service or a deliberately scoped SQL-backed fallback with documented
limits.

## Runtime constraints

The current API starter requires Python 3.11+. The known shared-hosting
environment previously evaluated for this project exposes Python 3.9.25 and
does not currently provide Node/npm or a working container runtime. It cannot
run the current starter unchanged. Before claiming support for a host, the
installer must verify Python/runtime availability, dependency installation,
persistent process support, cron, database engine, outbound HTTPS, filesystem
permissions, and resource limits.

The web application should eventually support a static build served by Apache
or another ordinary web server. This avoids requiring a persistent Node.js
server for the shared profile. The API runtime remains a separate compatibility
decision; do not introduce a second divergent backend without an explicit ADR.

## Configuration

- COORGLE_DEPLOYMENT_PROFILE: auto, shared, vps, or managed.
- DATABASE_URL: database connection URL.
- COORGLE_QUEUE_BACKEND: database or redis.
- REDIS_URL: required when Redis queue is selected.
- COORGLE_WORKERS_ENABLED: explicit opt-in for worker-backed capabilities.
- LOCAL_MODEL_BASE_URL: configured local model endpoint.
- S3 settings: endpoint, bucket, access key ID, and secret access key.

Secrets must never be returned by capability endpoints or written to logs.
Auto is the default and invalid profile values fall back to auto.

## Current implementation boundary

The first capability detector reports configured infrastructure only. It does
not yet prove that a database is reachable, that migrations have run, or that a
worker is healthy. A later readiness check must validate those conditions
without leaking credentials or blocking the liveness endpoint.
