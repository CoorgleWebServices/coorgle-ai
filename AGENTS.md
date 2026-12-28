# Repository working agreement

These instructions apply to every contributor and every automated coding tool working in this repository. They are intentionally technology- and discipline-neutral: contributors may work on frontend, backend, infrastructure, integrations, product design, testing, documentation, or any other area.

## Product direction

Coorgle is being built as a general-purpose, modular platform for creating, connecting, operating, and governing software capabilities. It must remain useful to developers with different backgrounds and must not assume that a contributor or customer specialises in any particular technology.

Optional intelligent services, agents, models, and automation are capabilities within the platform, not prerequisites for using it. Keep core identity, tenancy, permissions, APIs, execution, observability, billing, and deployment independent of any one provider or framework.

## Before changing code

1. Read this file, `README.md`, `CONTRIBUTING.md`, the relevant architecture documents, and the applicable roadmap item.
2. Inspect the existing implementation, tests, migrations, open issues, and current CI state. Do not assume a feature is absent or complete based only on its roadmap label.
3. Identify the user outcome, acceptance criteria, affected modules, data changes, security implications, and deployment impact.
4. Prefer a focused, incremental change over a broad rewrite. Preserve existing behaviour unless the task explicitly changes it.

## Architecture rules

- Start with a modular monolith. Extract services only when scale, isolation, or operational evidence justifies it.
- Keep domain contracts stable and provider-neutral. Put vendor-specific code behind adapters.
- Keep the web client, API, background execution, persistence, and integrations separated by clear boundaries.
- Enforce authentication, organisation/workspace membership, roles, and resource ownership on the server for every operation.
- Treat all external input, imported documents, tool output, provider output, and user-supplied configuration as untrusted.
- Use explicit schemas, validation, bounded timeouts, retries with backoff, idempotency keys, and structured errors where appropriate.
- Run long-lived or retryable work in background workers. Do not rely on a browser tab or long-lived HTTP request as a job runner.
- Make auditability, observability, accessibility, internationalisation readiness, and operational recovery part of feature design.
- Do not expose secrets to browser code, source control, logs, error messages, or client-visible configuration.
- Use migrations for schema changes. Migrations must be reviewable, reversible where practical, and tested against supported databases.
- Design for capability-based deployment. Do not silently require Docker, Redis, PostgreSQL extensions, persistent processes, or a specific hosting provider without documenting the requirement and a fallback where feasible.

## Implementation quality

- Use the existing language, framework, naming, formatting, and module conventions.
- Keep functions and modules cohesive. Avoid unnecessary abstractions and premature microservices.
- Validate at trust boundaries. Do not rely on frontend checks for authorization.
- Add tests for success, validation failures, permission boundaries, failure paths, and important regressions.
- Update API contracts, examples, environment templates, architecture notes, and deployment instructions when behaviour changes.
- Never add real credentials, private customer data, production dumps, or generated secrets.
- Do not introduce a dependency without explaining why it is needed and checking maintenance, licence, and security posture.
- Avoid breaking API or database compatibility without a documented migration and transition plan.

## Required workflow for every task

1. State the problem and acceptance criteria in the issue, pull request, or task notes.
2. Inspect relevant code and run the smallest useful baseline checks.
3. Implement the change and add/update tests.
4. Run formatting, linting, type checks, unit/integration tests, migration checks, and production builds that apply to the changed area.
5. Review the diff for security, tenant isolation, performance, accessibility, and accidental scope expansion.
6. Update documentation and the progress tracker.
7. Commit with a concise imperative message. Use a branch and pull request for changes that need review; never force-push or rewrite shared history.
8. Report exactly what changed, what was tested, results, known limitations, and the next task. Never claim a check passed unless it was actually run and passed.

If a check cannot be run, say why and record the remaining verification. Do not hide failures or weaken tests merely to obtain a green build.

## Security and data handling

- Apply least privilege and deny by default.
- Check tenant ownership on every read, write, export, background job, webhook, and file access.
- Store passwords using an established password-hashing algorithm and store session credentials as hashes where applicable.
- Use secure, HttpOnly, SameSite cookies for browser sessions where supported; protect state-changing cookie-authenticated requests against CSRF.
- Validate webhook signatures and prevent replay where applicable.
- Redact secrets and personal data from logs. Define retention and deletion behaviour for stored user data.
- Require explicit approval for irreversible, externally visible, financial, or privilege-changing actions.
- Keep dependency and runtime versions supported; address security advisories promptly.

## Definition of done

A task is done only when:
- Its stated acceptance criteria are met.
- Automated tests cover its important behaviour and permission boundaries.
- Relevant checks pass, or unrun checks are explicitly recorded.
- Documentation, migrations, and deployment notes are updated.
- No known critical security or data-integrity issue is introduced.
- The change is committed and its status is reflected in the roadmap.

A milestone is not complete because a screen exists or an endpoint returns success. Verify the end-to-end user journey, failure states, access controls, and operational behaviour.

## How to choose the next task

Use `docs/roadmap/master-plan.md` as the source of truth. Work on the highest-priority incomplete dependency first. Keep the roadmap honest: mark work as complete only after verifying the acceptance criteria in the repository and CI. Record blockers and decisions instead of silently skipping them.
