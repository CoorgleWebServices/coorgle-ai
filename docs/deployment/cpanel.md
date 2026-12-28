# Deploy Coorgle AI with cPanel Node.js hosting

This guide targets cPanel hosting that exposes **Setup Node.js App** (CloudLinux
Node.js Selector or an equivalent Passenger-managed Node runtime).

## Recommended topology

Use cPanel for the Next.js web application and a separate VPS or managed Python
application host for FastAPI:

- `app.example.com`: Next.js application on cPanel Node.js App.
- `api.example.com`: FastAPI API on a Python 3.11+ host that supports a
  persistent ASGI server (Uvicorn), HTTPS, and reliable process supervision.
- Database: PostgreSQL on the API host/VPS initially. MySQL/MariaDB can be
  evaluated for a shared profile after migration compatibility is tested.
- Queue: database-backed jobs for lightweight tasks. Do not enable Redis-backed
  or durable worker features on ordinary shared hosting.
- Models: remote provider APIs. Do not plan to run local model weights on cPanel.

The current web preview does not yet call the API. The API URL below is a
deployment setting reserved for the frontend integration work; setting it does
not itself connect the UI to the API.

## Why the API is not installed as a normal cPanel Python app

The API is FastAPI (ASGI). The common cPanel Python Application / Passenger
setup is WSGI-oriented. Do not point Passenger directly at FastAPI's ASGI
application or use a generic `passenger_wsgi.py` shim and assume it works.
Install the API on cPanel only if your provider explicitly supports ASGI apps
or permits a supervised Uvicorn process that stays running. Otherwise keep the
API on a VPS. A cron job is not a substitute for a persistent API server.

## cPanel web application setup

1. Create DNS for `app.example.com` and enable its SSL certificate.
2. In cPanel, open **Setup Node.js App** and create an application:
   - Node version: 18.17+ (prefer a currently supported LTS version offered by
     your host).
   - Application mode: Production.
   - Application root: a private directory such as
     `coorgle-ai/apps/web` (not `public_html`).
   - Application URL: `app.example.com/`.
   - Startup file: `server.js`.
3. Clone or upload this repository outside the public document root. Point the
   Node application root at `apps/web`.
4. In the cPanel app terminal, run:
   ```bash
   npm install
   npm run build
   ```
   If your host offers a virtual environment activation command for the Node
   app, activate it before installing dependencies.
5. Add these environment variables in the Node application settings:
   - `NODE_ENV=production`
   - `NEXT_PUBLIC_API_BASE_URL=https://api.example.com` (when the API is
     deployed; this is not yet consumed by the preview UI).
6. Click **Restart** in the Node.js App panel.
7. Visit `https://app.example.com` and check the application logs if it does
   not load.

The cPanel Node application manager normally supplies the listening port to
Passenger. The included `server.js` reads `process.env.PORT`; do not hardcode
a public port or create a second listener.

## API host setup (VPS or ASGI-capable host)

Requirements: Python 3.11+, outbound HTTPS, persistent process supervision,
and a supported database. On the API host:

```bash
cd apps/api
python3.11 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install .
```

Set production environment variables in the host's secret manager or service
configuration. Example (replace every placeholder). The model API key must be
set only on the API host, never in a browser-exposed NEXT_PUBLIC variable:

```env
COORGLE_DEPLOYMENT_PROFILE=vps
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@DB_HOST:5432/DATABASE
COORGLE_QUEUE_BACKEND=database
COORGLE_WORKERS_ENABLED=false
COORGLE_SESSION_TTL_SECONDS=604800
COORGLE_MODEL_API_BASE_URL=https://api.openai.com/v1
COORGLE_MODEL_API_KEY=REPLACE_WITH_PROVIDER_KEY
COORGLE_MODEL_ID=REPLACE_WITH_MODEL_ID
```

Run migrations from `apps/api` with the same environment:

```bash
alembic upgrade head
```

Start the API under a process manager (systemd, Supervisor, or the platform's
supported process supervisor), behind an HTTPS reverse proxy:

```bash
uvicorn coorgle_api.main:app --host 127.0.0.1 --port 8000
```

Expose only the reverse proxy on the public network. Verify
`https://api.example.com/health` and
`https://api.example.com/api/v1/system/capabilities`. The first chat API is
`POST /api/v1/workspaces/{workspace_id}/chat`; send a bearer token and JSON
`{ "message": "Hello" }`. It stores the user and assistant messages in the
workspace after a successful model response. Conversation history is available
at `GET /api/v1/workspaces/{workspace_id}/conversations` and
`GET /api/v1/conversations/{conversation_id}/messages`. The current gateway
supports OpenAI-compatible `/chat/completions` providers; streaming, per-user
provider credentials, and model management UI are not implemented yet.

## Database and security checklist

- Create a dedicated production database and least-privilege database user.
- Use a unique, strong database password and TLS/private networking where
  supported. Never use the development credentials from the root
  `.env.example`.
- Keep `.env`, virtual environments, source files, logs, and backups outside
  `public_html`.
- Do not commit real API keys, database credentials, or session secrets.
- Enable HTTPS for both web and API hostnames.
- Restrict database network access to the API host; do not expose database
  ports publicly.
- Back up the database and test a restore before onboarding real users.
- Keep registration closed or otherwise controlled until the deployment's
  authentication and tenancy review is complete.
- Set resource limits and monitor cPanel Node process restarts and API logs.

## What shared hosting will not provide

Ordinary shared hosting is not the target for local LLM inference, long-running
agent executions, durable workflow workers, Redis services, or unrestricted
background daemons. Those capabilities belong on a VPS or managed execution
service. The current application is still a foundation/preview; deployment
does not mean model chat, streaming, or agent execution is implemented.

## Release/update procedure

For each release:

1. Back up the database.
2. Pull the intended Git commit.
3. Install locked dependencies (a committed npm lockfile should be added before
   production releases).
4. Run `npm run build` in `apps/web`.
5. Apply API migrations on the API host.
6. Restart the cPanel Node application and API process.
7. Verify the web page, API health endpoint, and a login/register smoke test.
8. Keep the previous known-good release available for rollback.

## Host-specific preflight still required

Before treating this as production-ready, confirm the provider's Node version,
memory/process limits, Passenger support, build memory, SSH/Git access, Python
3.11+ and ASGI availability (if considering colocating the API), database
engines, outbound HTTPS, and backup/restore options.
