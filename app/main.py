import os
import time
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app, Counter, Histogram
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

# Prometheus Metrics definition
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP Requests",
    ["method", "endpoint", "status"]
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP Request Latency",
    ["method", "endpoint"]
)

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    method = request.method
    endpoint = request.url.path
    if endpoint == "/metrics":
        return await call_next(request)
    try:
        response = await call_next(request)
        duration = time.time() - start_time
        REQUEST_COUNT.labels(method=method, endpoint=endpoint, status=response.status_code).inc()
        REQUEST_LATENCY.labels(method=method, endpoint=endpoint).observe(duration)
        return response
    except Exception as e:
        REQUEST_COUNT.labels(method=method, endpoint=endpoint, status=500).inc()
        raise e

# Mount prometheus
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    start_time = time.time()
    method = request.method
    path = request.url.path
    logger.info(f"Incoming request: {method} {path}")
    response = await call_next(request)
    duration = (time.time() - start_time) * 1000
    logger.info(f"Completed request: {method} {path} - Status: {response.status_code} - Latency: {duration:.2f}ms")
    return response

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
        "version": "1.0.0-release",
        "environment": os.getenv("ENV", "production")
    }
