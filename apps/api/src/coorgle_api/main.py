from fastapi import FastAPI

app = FastAPI(
    title="Coorgle AI API",
    description="The open platform for connected AI agents.",
    version="0.1.0",
)


@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "coorgle-ai-api"}


@app.get("/api/v1", tags=["system"])
async def api_root() -> dict[str, str]:
    return {"name": "Coorgle AI", "api_version": "v1", "status": "foundation"}
