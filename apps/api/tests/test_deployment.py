from coorgle_api.deployment import detect_capabilities


def test_shared_host_configuration_reports_configured_capabilities(monkeypatch):
    monkeypatch.setenv("COORGLE_DEPLOYMENT_PROFILE", "shared")
    monkeypatch.setenv("DATABASE_URL", "mysql://user:pass@localhost/coorgle")
    monkeypatch.setenv("COORGLE_QUEUE_BACKEND", "database")
    monkeypatch.delenv("REDIS_URL", raising=False)
    monkeypatch.delenv("LOCAL_MODEL_BASE_URL", raising=False)
    monkeypatch.delenv("COORGLE_WORKERS_ENABLED", raising=False)

    capabilities = detect_capabilities().as_dict()

    assert capabilities["profile"] == "shared"
    assert capabilities["database.mysql"] is True
    assert capabilities["database.postgresql"] is False
    assert capabilities["queue.database"] is True
    assert capabilities["queue.redis"] is False
    assert capabilities["models.remote"] is True
    assert capabilities["models.local"] is False
    assert capabilities["workflows.basic"] is True
    assert capabilities["workflows.durable"] is False


def test_durable_features_require_workers_and_a_queue(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/coorgle")
    monkeypatch.setenv("COORGLE_QUEUE_BACKEND", "redis")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.setenv("COORGLE_WORKERS_ENABLED", "true")

    capabilities = detect_capabilities().as_dict()

    assert capabilities["queue.redis"] is True
    assert capabilities["agents.advanced"] is True
    assert capabilities["workflows.durable"] is True


def test_invalid_profile_falls_back_to_auto(monkeypatch):
    monkeypatch.setenv("COORGLE_DEPLOYMENT_PROFILE", "not-a-profile")
    assert detect_capabilities().profile == "auto"
