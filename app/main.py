import logging
import os
import random
import time

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse, PlainTextResponse
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

APP_NAME = os.getenv("APP_NAME", "demo-api")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(APP_NAME)

app = FastAPI(title="Monitoring Lab Demo API")

REQUEST_COUNT = Counter(
    "app_http_requests_total",
    "Total HTTP requests handled by the demo app",
    ["method", "path", "status"],
)
REQUEST_LATENCY = Histogram(
    "app_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["path"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2, 5),
)


def _record(method: str, path: str, status: int, duration: float) -> None:
    REQUEST_COUNT.labels(method=method, path=path, status=str(status)).inc()
    REQUEST_LATENCY.labels(path=path).observe(duration)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
        status = response.status_code
    except Exception:
        duration = time.perf_counter() - start
        _record(request.method, request.url.path, 500, duration)
        logger.exception("unhandled error path=%s", request.url.path)
        return JSONResponse({"error": "internal error"}, status_code=500)

    duration = time.perf_counter() - start
    _record(request.method, request.url.path, status, duration)
    if status >= 500:
        logger.error("request failed method=%s path=%s status=%s duration=%.3fs", request.method, request.url.path, status, duration)
    elif status >= 400:
        logger.warning("request client_error method=%s path=%s status=%s duration=%.3fs", request.method, request.url.path, status, duration)
    else:
        logger.info("request ok method=%s path=%s status=%s duration=%.3fs", request.method, request.url.path, status, duration)
    return response


@app.get("/")
def root():
    return {"service": APP_NAME, "status": "ok", "message": "Hello from demo API"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/api/items")
def items():
    time.sleep(random.uniform(0.01, 0.15))
    return {"items": [{"id": 1, "name": "alpha"}, {"id": 2, "name": "beta"}]}


@app.get("/api/flaky")
def flaky():
    """Endpoint that intentionally returns 500/404 periodically to generate alertable errors."""
    roll = random.random()
    if roll < 0.20:
        return JSONResponse({"error": "simulated internal server error"}, status_code=500)
    if roll < 0.35:
        return JSONResponse({"error": "simulated not found"}, status_code=404)
    time.sleep(random.uniform(0.02, 0.3))
    return {"status": "ok", "note": "sometimes fails on purpose"}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/favicon.ico")
def favicon():
    return PlainTextResponse("", status_code=204)
