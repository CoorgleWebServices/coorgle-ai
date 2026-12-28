from fastapi import FastAPI

from coorgle_api.auth import router as auth_router
from coorgle_api.chat import router as chat_router
from coorgle_api.deployment import detect_capabilities
from coorgle_api.tenancy import router as tenancy_router

app = FastAPI(
    title="Coorgle AI API",
    description="The open platform for connected AI agents.",
    version="0.2.0",
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(tenancy_router, prefix="/api/v1")
app.include_router(chat_router, prefix="/api/v1")


@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "coorgle-ai-api"}


@app.get("/api/v1", tags=["system"])
async def api_root() -> dict[str, str]:
    return {"name": "Coorgle AI", "api_version": "v1", "status": "foundation"}


@app.get("/api/v1/system/capabilities", tags=["system"])
async def system_capabilities() -> dict[str, bool | str]:
    """Return configured feature capabilities, never configuration secrets."""
    return detect_capabilities().as_dict()
