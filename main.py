"""Eternal Racing Backend - FastAPI application entry point."""

from fastapi import FastAPI

from api.horse_router import router as horse_router

app = FastAPI(
    title="Eternal Racing Backend",
    description="Backend API for the Eternal Ranch / Eternal Racing 3D horse metaverse.",
    version="0.1.0",
)

app.include_router(horse_router)


@app.get("/health")
def health_check() -> dict:
    """Simple health check endpoint."""
    return {"status": "ok"}
