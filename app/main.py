import json
import logging
import time
import uuid
from fastapi import Request
from itertools import count
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi import Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

app = FastAPI(title="Todo API")
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("todo-api")

REQUESTS = Counter("http_requests_total", "Request count", ["method", "path", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Response time", ["path"])

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception:
        logger.exception(json.dumps({"request_id": request_id, "error": "unhandled"}))
        raise
    finally:
        logger.info(json.dumps({
            "request_id": request_id,
            "trace_id": format(trace.get_current_span().get_span_context().trace_id, "032x"),
            "method": request.method,
            "path": request.url.path,
            "status": status,
            "duration_ms": round((time.perf_counter() - start) * 1000, 2),
        }))
        route = request.scope.get("route")
        path = route.path if route else "unmatched"
        REQUESTS.labels(request.method, path, status).inc()
        LATENCY.labels(path).observe(time.perf_counter() - start)
todos = {}          # stored in memory, lost on restart
ids = count(1)

class TodoIn(BaseModel):
    title: str = Field(min_length=1, max_length=100)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/todos")
def list_todos():
    return list(todos.values())

@app.post("/todos", status_code=201)
def create_todo(item: TodoIn):
    todo = {"id": next(ids), "title": item.title}
    todos[todo["id"]] = todo
    return todo

@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    if todos.pop(todo_id, None) is None:
        raise HTTPException(status_code=404, detail="Todo not found")

provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)
FastAPIInstrumentor.instrument_app(app)