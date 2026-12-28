"""Deployment profile and capability detection.

A profile is deployment intent; capabilities are derived from configuration.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import urlparse

VALID_PROFILES = {"auto", "shared", "vps", "managed"}


@dataclass(frozen=True)
class DeploymentCapabilities:
    profile: str
    database_mysql: bool
    database_postgresql: bool
    queue_database: bool
    queue_redis: bool
    models_remote: bool
    models_local: bool
    agents_basic: bool
    agents_advanced: bool
    workflows_basic: bool
    workflows_durable: bool
    storage_local: bool
    storage_s3: bool

    def as_dict(self) -> dict[str, bool | str]:
        return {
            "profile": self.profile,
            "database.mysql": self.database_mysql,
            "database.postgresql": self.database_postgresql,
            "queue.database": self.queue_database,
            "queue.redis": self.queue_redis,
            "models.remote": self.models_remote,
            "models.local": self.models_local,
            "agents.basic": self.agents_basic,
            "agents.advanced": self.agents_advanced,
            "workflows.basic": self.workflows_basic,
            "workflows.durable": self.workflows_durable,
            "storage.local": self.storage_local,
            "storage.s3": self.storage_s3,
        }


def _profile() -> str:
    requested = os.getenv("COORGLE_DEPLOYMENT_PROFILE", "auto").strip().lower()
    return requested if requested in VALID_PROFILES else "auto"


def detect_capabilities() -> DeploymentCapabilities:
    """Detect configured capabilities without exposing credentials."""
    database_url = os.getenv("DATABASE_URL", "")
    scheme = urlparse(database_url).scheme.lower().split("+")[0]
    mysql = scheme in {"mysql", "mariadb"}
    postgres = scheme in {"postgres", "postgresql"}

    queue_backend = os.getenv("COORGLE_QUEUE_BACKEND", "database").strip().lower()
    redis_url = os.getenv("REDIS_URL", "").strip()
    redis = queue_backend == "redis" and bool(redis_url)
    database_queue = queue_backend == "database" and (mysql or postgres)

    local_model = bool(os.getenv("LOCAL_MODEL_BASE_URL", "").strip())
    s3 = all(os.getenv(key, "").strip() for key in (
        "S3_ENDPOINT_URL", "S3_BUCKET", "S3_ACCESS_KEY_ID", "S3_SECRET_ACCESS_KEY"
    ))
    workers = os.getenv("COORGLE_WORKERS_ENABLED", "false").strip().lower() in {
        "1", "true", "yes", "on"
    }
    durable_workflows = workers and (database_queue or redis)

    return DeploymentCapabilities(
        profile=_profile(),
        database_mysql=mysql,
        database_postgresql=postgres,
        queue_database=database_queue,
        queue_redis=redis,
        models_remote=True,
        models_local=local_model,
        agents_basic=True,
        agents_advanced=durable_workflows,
        workflows_basic=True,
        workflows_durable=durable_workflows,
        storage_local=True,
        storage_s3=s3,
    )
