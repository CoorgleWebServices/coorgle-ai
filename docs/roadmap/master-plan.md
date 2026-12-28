# Product roadmap and delivery plan

This is the delivery source of truth for the repository. It is written for product, design, engineering, infrastructure, QA, security, and documentation contributors. The platform is intended for developers and teams with varied technical backgrounds; no specialist background should be assumed.

## Product direction

Build a dependable, extensible platform for creating, connecting, running, monitoring, and governing software capabilities. The platform should support conventional application services and optional intelligent, agent-based, and automated capabilities through common contracts.

The core must not depend on a single model vendor, agent framework, integration provider, database, or hosting company. A user should be able to adopt only the capabilities they need.

## Delivery principles

1. Ship working end-to-end user journeys, not disconnected demo screens.
2. Keep core services provider-neutral and integrations replaceable.
3. Make identity, tenant isolation, permission checks, audit trails, and data protection foundational.
4. Prefer a modular monolith until real operational needs justify service extraction.
5. Support local development and practical deployment profiles, including constrained hosting environments where technically possible.
6. Make reliability, observability, accessibility, documentation, and maintainability release requirements.
7. Track implementation honestly. A planned or partially implemented item is not complete.

## Current repository baseline

The repository currently contains:
- A Next.js web application and a FastAPI service.
- Initial user registration, login, session authentication, organisation/workspace membership, and audit-log foundations.
- Initial conversation persistence and a configured OpenAI-compatible chat gateway.
- SQLAlchemy models and Alembic migrations.
- Basic CI workflows and deployment guidance for a split web/API setup.

Important gaps remain. The current chat request path is non-streaming; a complete browser authentication flow, full workspace experience, provider management, background execution, and the broader capability areas below still need implementation and verification. Treat this list as an inspection baseline, not as a substitute for checking current code and CI.

## Roadmap and priority

### Phase 0 — Engineering foundation and governance
**Priority: P0 · In progress**

- Establish repository-wide contributor instructions and a single delivery roadmap.
- Define module boundaries, API conventions, error formats, configuration rules, and compatibility policy.
- Establish reproducible local setup, pinned dependencies, CI checks, formatting, linting, type checking, and test coverage.
- Add environment validation, health/readiness checks, structured logging, request IDs, and safe error handling.
- Define supported database, runtime, and deployment profiles.
- Add dependency scanning, secret scanning, and a documented release process.

**Exit criteria:** A new contributor can set up the project from documentation, run all applicable checks, understand module boundaries, and make a change without undocumented steps.

### Phase 1 — Identity, organisations, workspaces, and access control
**Priority: P0 · Partially implemented**

- Complete browser sign-up, sign-in, sign-out, session renewal/expiry, and account recovery.
- Use secure server-managed browser sessions; do not expose bearer credentials to browser storage.
- Complete organisation and workspace creation, switching, invitations, membership management, and role administration.
- Define role and permission matrices for users, administrators, owners, service accounts, and resources.
- Enforce tenant isolation for API requests, background jobs, files, exports, and integrations.
- Add audit events for security-sensitive and administrative actions.

**Exit criteria:** Complete browser-to-API identity journeys work; users cannot access another tenant's resources; role and membership changes are tested and audited.

### Phase 2 — Core workspace and communication
**Priority: P0 · Partially implemented**

- Build a usable authenticated workspace shell with navigation and responsive layouts.
- Add workspace and conversation selection, creation, rename, archive, deletion, and pagination.
- Complete message persistence, ordering, retry behaviour, cancellation, and error states.
- Add streaming responses using a documented transport and reconnection behaviour.
- Add configurable capability selection without exposing provider credentials.
- Add request history, latency, usage, and outcome records.
- Provide accessible empty, loading, offline, and failure states.

**Exit criteria:** A user can sign in, enter a workspace, complete a conversation, refresh, and recover the full history. Streaming and failure handling are tested.

### Phase 3 — Provider and integration management
**Priority: P1 · Planned**

- Create a provider registry with capability discovery and health status.
- Store credentials encrypted at rest using a managed key or documented secret-management mechanism.
- Add create, test, rotate, disable, and delete credential flows with role checks.
- Normalise provider requests, streaming events, usage, rate limits, and errors.
- Support local and hosted providers through adapters.
- Add configurable routing, fallback, timeout, retry, and budget policies.
- Prevent arbitrary user-supplied endpoints from creating SSRF or credential-exfiltration paths.

**Exit criteria:** Administrators can safely configure and test providers; credentials never leave trusted server-side boundaries; provider failures are observable and recoverable.

### Phase 4 — Agent and task execution
**Priority: P1 · Planned**

- Define versioned agent/task specifications and immutable published versions.
- Build a framework-neutral execution contract and adapter interface.
- Add execution records, lifecycle states, cancellation, deadlines, retries, and idempotency.
- Execute long-running tasks in isolated workers with resource limits.
- Add run history, event timelines, logs, traces, and structured outputs.
- Add permission-scoped context, tool access, and data access.
- Add human approval gates for sensitive or irreversible actions.

**Exit criteria:** A versioned task can be launched, monitored, cancelled, retried safely, and audited without relying on a browser session.

### Phase 5 — Tools, integrations, and extensibility
**Priority: P1 · Planned**

- Define a versioned tool contract with typed input/output schemas and permission declarations.
- Build an integration registry, connection lifecycle, health checks, and secret handling.
- Add standard protocol adapters where useful, including MCP and A2A.
- Support webhooks with signature verification, replay protection, and delivery logs.
- Add per-tool allowlists, timeouts, quotas, sandboxing, and approval policies.
- Provide a developer SDK, examples, and integration test harness.
- Do not permit arbitrary code execution in the API process.

**Exit criteria:** Integrations can be installed, configured, permissioned, monitored, disabled, and upgraded without compromising tenant boundaries.

### Phase 6 — Workflow orchestration
**Priority: P2 · Planned**

- Define versioned workflow graphs, typed nodes/edges, validation, and execution semantics.
- Add triggers, schedules, manual runs, branching, parallel steps, retries, and compensation.
- Add durable state, pause/resume, approvals, and human input.
- Add run timelines, step-level logs, traces, and replay-safe behaviour.
- Provide a visual editor only after the underlying workflow contracts and runtime are stable.
- Include concurrency controls, quotas, and tenant-level limits.

**Exit criteria:** A workflow can be created, validated, versioned, run, paused, resumed, retried, and audited reliably.

### Phase 7 — Knowledge, files, and data access
**Priority: P2 · Planned**

- Add secure file and source registration, ingestion jobs, indexing, and deletion.
- Preserve source provenance, version history, access policies, and ownership.
- Add permission-aware search and retrieval across supported data stores.
- Add document parsing, chunking, indexing, and re-indexing pipelines.
- Add retention, export, deletion, and audit controls.
- Support relational and vector retrieval through replaceable adapters.

**Exit criteria:** Users only retrieve sources they are authorised to access; ingestion and deletion are traceable; source changes are reflected predictably.

### Phase 8 — Observability, evaluation, governance, and operations
**Priority: P1/P2 · Planned**

- Add structured logs, metrics, traces, dashboards, alerts, and request correlation.
- Track usage, latency, errors, quotas, budgets, and cost attribution by tenant and capability.
- Add configurable policies, moderation/safety controls where applicable, and approval workflows.
- Add evaluation datasets, repeatable test runs, quality comparisons, and regression gates.
- Add admin views for users, organisations, jobs, providers, integrations, and incidents.
- Define retention, backup, restore, disaster recovery, and incident response procedures.

**Exit criteria:** Operators can explain system health, investigate failures, attribute usage, enforce limits, and restore service and data.

### Phase 9 — Billing, plans, and commercial controls
**Priority: P2 · Planned**

- Define plans, entitlements, quotas, metering, and overage behaviour.
- Add tenant-level usage summaries and budget controls.
- Integrate payment providers through replaceable adapters.
- Add invoices, subscription lifecycle, payment events, and reconciliation.
- Ensure billing events are idempotent and auditable.

**Exit criteria:** Entitlements and metering are enforced server-side and billing records can be reconciled.

### Phase 10 — Release readiness and ecosystem
**Priority: P2 · Planned**

- Complete security review, penetration testing, dependency review, and tenant-isolation testing.
- Validate supported hosting profiles and document minimum resource requirements.
- Add automated deployment, migrations, rollback, backups, and release notes.
- Publish API documentation, SDKs, examples, extension guides, and operational runbooks.
- Establish compatibility policy, deprecation policy, and support process.
- Consider a public extension directory only after permission, review, signing, and isolation mechanisms are ready.

**Exit criteria:** A clean installation can be deployed, upgraded, monitored, backed up, restored, and operated using published instructions.

## Explicitly deferred until justified

- Microservice decomposition and Kubernetes.
- Public marketplace or unreviewed third-party code execution.
- Enterprise single sign-on and advanced directory provisioning.
- Visual workflow builder before durable workflow execution is stable.
- Complex multi-region active-active deployment.

These are not forbidden; they require a written decision, a clear user need, and an operational justification.

## Progress tracking format

For each roadmap item, use one of these states:
- **Not started:** no implementation exists.
- **In progress:** implementation is underway or materially incomplete.
- **In review:** implementation exists and is awaiting review or verification.
- **Blocked:** progress depends on a named decision or external dependency.
- **Done:** acceptance criteria are met and evidence is linked.

Every status update should include:
- User outcome and acceptance criteria.
- Relevant issue/PR and commit links.
- Files/modules changed.
- Tests and CI results.
- Security, migration, and deployment impact.
- Known limitations and the next dependency.

Do not mark an entire phase complete because a subset of its bullets is implemented. Break work into independently verifiable tasks and update this document as evidence changes.
