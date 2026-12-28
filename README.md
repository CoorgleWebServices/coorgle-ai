# Coorgle AI

**An extensible platform for building, connecting, running, and governing software capabilities.**

Coorgle is designed for developers and teams across disciplines. It provides common foundations for applications, services, integrations, task execution, automation, and optional intelligent capabilities. You can adopt the parts you need without committing the whole stack to one vendor, framework, or hosting provider.

## What the platform is building

- Identity, organisations, workspaces, membership, and permissions.
- A provider-neutral gateway for external and local services.
- Versioned agents, tools, integrations, and background task execution.
- Durable workflows, approvals, schedules, and event history.
- Permission-aware files, knowledge sources, and data access.
- Observability, usage controls, governance, and administration.
- Flexible deployment profiles for local, VPS, shared-hosting-compatible web deployments, and managed infrastructure.

See the [product roadmap](docs/roadmap/master-plan.md) for phases, priorities, acceptance criteria, and current implementation status.

## Repository layout

```text
apps/api/       FastAPI service, authentication, tenancy, migrations
apps/web/       Next.js application
docs/           Architecture, decisions, deployment, and roadmap
AGENTS.md       Instructions for all repository contributors and coding tools
```

## Local API development

Requirements: Docker Compose and Python 3.11+.

```bash
cp .env.example .env
docker compose up -d postgres redis
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
set -a && source ../../.env && set +a
alembic upgrade head
uvicorn coorgle_api.main:app --reload --port 8000
```

API health check: http://127.0.0.1:8000/health

Interactive API documentation: http://127.0.0.1:8000/docs

## Deployment

The platform uses capability-driven deployment profiles. The web application and API can be deployed separately where the hosting environment requires it. Shared-hosting support depends on the provider's actual runtime, database, process, and cron capabilities. The current API requires Python 3.11+ and an ASGI-capable runtime.

- [Deployment profiles](docs/architecture/deployment-profiles.md)
- [cPanel deployment guide](docs/deployment/cpanel.md)

## How to contribute

Read [AGENTS.md](AGENTS.md) and [CONTRIBUTING.md](CONTRIBUTING.md) before making changes. Contributors from frontend, backend, infrastructure, QA, product, design, security, and documentation disciplines are welcome.

## Architecture principles

1. Start with a modular monolith; extract services only when justified.
2. Keep core contracts provider- and framework-neutral.
3. Enforce permissions and tenant boundaries in the backend.
4. Treat external input and integration output as untrusted.
5. Require approval for sensitive or irreversible actions.
6. Run long-lived work in durable background workers.
7. Make observability, accessibility, security, and deployment constraints part of feature design.

## License

Apache License 2.0. See [LICENSE](LICENSE).
