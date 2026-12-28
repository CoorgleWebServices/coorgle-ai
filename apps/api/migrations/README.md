# Database migrations

From the API directory, install the project and run:

```bash
pip install -e .
alembic upgrade head
```

Set DATABASE_URL before running Alembic. Supported SQLAlchemy URL forms are
documented in docs/architecture/authentication-and-tenancy.md. Never run
schema migrations automatically during API startup in production.

Create a new migration with:

```bash
alembic revision --autogenerate -m "describe schema change"
```

Review generated migrations manually for both MySQL/MariaDB and PostgreSQL
before applying them to production data.
