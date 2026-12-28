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
apps/api/       FastAPI application
apps/web/       Next.js application
docs/           Architecture, decisions, and roadmap
```

## Local development

Requirements: Docker Compose, Python 3.11+, Node.js 20+.

```bash
cp .env.example .env
docker compose up -d postgres redis
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn coorgle_api.main:app --reload --port 8000
```

API health check: http://127.0.0.1:8000/health

## Principles

1. Start as a modular monolith; extract services only when justified.
2. Keep model, agent, tool, workflow, knowledge, and execution interfaces provider-neutral.
3. Enforce tenant permissions in the backend.
4. Treat model output and retrieved content as untrusted.
5. Require human approval for sensitive actions.
6. Run long-lived work in background workers.

## License

Apache License 2.0. See [LICENSE](LICENSE).
