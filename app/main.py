import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints import router as api_router
from app.utils.logger import setup_logging

setup_logging()
logger = logging.getLogger("sentinel_demo")

app = FastAPI(title="Sentinel Demo Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}

@app.get("/healthz", tags=["Health"])
def healthz():
    return {"status": "ok"}

@app.get("/ready", tags=["Health"])
def readiness_check():
    return {"status": "ready"}

@app.get("/version", tags=["Diagnostics"])
def get_version():
    return {
        "version": "1.0.0",
        "environment": os.getenv("ENV", "production")
    }
