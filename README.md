# Coorgle AI

**The open platform for connected AI agents.**

Coorgle AI is an open, framework-independent platform for connecting models, agents, tools, workflows, and knowledge systems. It is designed for self-hosting, extensibility, secure multi-tenancy, and interoperability.

## Initial goals

- Connect hosted and local model providers through one gateway.
- Create, version, run, and publish AI agents.
- Coordinate multi-agent teams and durable workflows.
- Ground agents in permission-aware knowledge sources.
- Integrate tools through open standards such as MCP and A2A.
- Provide observability, evaluation, governance, and cost controls.

## Repository layout

```text
apps/api/       FastAPI API, authentication, tenancy, migrations
apps/web/       Next.js application
docs/           Architecture, decisions, and roadmap
```

## Local API development

Requirements: Docker Compose, Python 3.11+.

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

## Authentication quick start

Register the first user and create an organisation plus a default workspace:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"owner@example.com","password":"change-this-long-password","display_name":"Workspace Owner","organization_name":"Example Org"}'
```

Use the returned `access_token` as a bearer token for authenticated endpoints.
See [authentication and tenancy](docs/architecture/authentication-and-tenancy.md)
for the API surface and current security limitations.

## Deployment profiles

Coorgle AI is one product with capability-driven deployment profiles for
shared hosting, VPS, and managed cloud. Shared hosting support depends on the
host's actual runtime, database, process, and cron capabilities. The current
FastAPI API requires Python 3.11+. See the
[deployment profiles](docs/architecture/deployment-profiles.md) and
[cPanel deployment guide](docs/deployment/cpanel.md).

## Principles

1. Start as a modular monolith; extract services only when justified.
2. Keep model, agent, tool, workflow, knowledge, and execution interfaces provider-neutral.
3. Enforce tenant permissions in the backend.
4. Treat model output and retrieved content as untrusted.
5. Require human approval for sensitive actions.
6. Run long-lived work in background workers.

## License

Apache License 2.0. See [LICENSE](LICENSE).
