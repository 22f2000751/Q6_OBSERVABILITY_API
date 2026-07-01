from fastapi import FastAPI, Request, Query
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
import time
import uuid
from collections import deque

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

EMAIL = "22f2000751@ds.study.iitm.ac.in"

startup_time = time.time()

# Prometheus Counter
REQUEST_COUNTER = Counter(
    "http_requests_total",
    "Total HTTP Requests"
)

# Store last logs
logs = deque(maxlen=200)


@app.middleware("http")
async def log_requests(request: Request, call_next):

    request_id = str(uuid.uuid4())

    REQUEST_COUNTER.inc()

    response = await call_next(request)

    logs.append({
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": request_id
    })

    return response


@app.get("/work")
def work(n: int = Query(...)):

    for _ in range(n):
        pass

    return {
        "email": EMAIL,
        "done": n
    }


@app.get("/metrics")
def metrics():

    return Response(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/healthz")
def health():

    return {
        "status": "ok",
        "uptime_s": time.time() - startup_time
    }


@app.get("/logs/tail")
def tail(limit: int = 10):

    return list(logs)[-limit:]