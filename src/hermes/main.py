# src/hermes/main.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from prometheus_client import Counter
import uvicorn
from .config.settings import settings
from .api import system, files
import time

app = FastAPI(title=settings.APP_NAME, version="0.1.0")

# setup logging
logger.remove()
logger.add(lambda msg: print(msg, end=""), level=settings.LOG_LEVEL)

REQUEST_COUNTER = Counter("hermes_requests_total", "Total requests")
BYTES_SERVED = Counter("hermes_bytes_served_total", "Total bytes served")

# register routers
app.include_router(system.router)
app.include_router(files.router)

# CORS - only local allowed by default
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", f"http://{settings.HOST}"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "app": settings.APP_NAME}


@app.get("/metrics")
async def metrics():
    # expose default registry
    data = generate_latest()
    return PlainTextResponse(data, media_type=CONTENT_TYPE_LATEST)


# simple timing middleware for observability
class TimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.time()
        REQUEST_COUNTER.inc()
        response = await call_next(request)

        content_length = response.headers.get("content-length")
        if content_length and content_length.isdigit():
            BYTES_SERVED.inc(int(content_length))

        elapsed = time.time() - start
        logger.info(f"{request.method} {request.url} completed in {elapsed:.3f}s")
        return response


app.add_middleware(TimingMiddleware)


# exception handler that logs
@app.exception_handler(Exception)
async def all_exception_handler(request, exc):
    logger.exception("Unhandled exception: {}", exc)
    return JSONResponse({"detail": "internal error"}, status_code=500)


if __name__ == "__main__":
    # prefer UDS/named pipe if provided but fall back to TCP on Windows
    # NOTE: uvicorn --uds does not work on Windows the same way; running on TCP is safe default
    host = settings.HOST
    port = settings.PORT
    uvicorn.run(
        "src.hermes.main:app",
        host=host,
        port=port,
        log_level=settings.LOG_LEVEL,
        workers=1,
    )
