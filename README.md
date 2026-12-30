# Todo API: DevOps Project

A small REST API (FastAPI) used to practice DevOps end to end: tests, Docker, CI/CD,
observability, security scans and Kubernetes.

## Architecture

Client → FastAPI app → `/metrics` → Prometheus → Grafana dashboard
The app also writes structured JSON logs and OpenTelemetry traces.

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/todos` | List to-dos |
| POST | `/todos` | Create a to-do |
| DELETE | `/todos/{id}` | Delete a to-do |
| GET | `/metrics` | Prometheus metrics |

To-dos are stored in memory, so they are lost on restart.

## Run locally

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
python -m uvicorn app.main:app --reload
```

Open http://localhost:8000/docs

## API examples

```bash
curl.exe http://localhost:8000/health
Invoke-RestMethod -Method Post -Uri http://localhost:8000/todos -ContentType "application/json" -Body '{"title":"learn devops"}'
curl.exe http://localhost:8000/todos
curl.exe -X DELETE http://localhost:8000/todos/ID   # replace ID with the id returned by POST
```

## Docker

```bash
docker build -t todo-api .
docker run --rm -p 8000:8000 todo-api
```

Published image: `faraho/todo-api:latest`

## Docker Compose (API + Prometheus + Grafana)

```bash
docker compose up --build
```

- API: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin / admin), add Prometheus at `http://prometheus:9090`

## Observability

- **Logs:** one JSON line per request (request ID, trace ID, method, path, status, duration).
- **Metrics:** `http_requests_total` and `http_request_duration_seconds` at `/metrics`.
- **Tracing:** OpenTelemetry spans printed to the console, linked to logs by `trace_id`.

## Security

- **SAST:** Bandit (`python -m bandit -r app`), report in `reports/bandit-report.txt`.
- **DAST:** OWASP ZAP API scan, report in `reports/zap-report.html`.

## Kubernetes (kind)

```bash
kind create cluster --name todo
docker build -t todo-api:local .
kind load docker-image todo-api:local --name todo
kubectl apply -f k8s/
kubectl port-forward service/todo-api 8080:80
```

Open http://localhost:8080/docs. The Deployment runs 2 replicas with readiness and liveness probes on `/health`.

## CI/CD

GitHub Actions workflow (`.github/workflows/ci.yml`): test and scan on every pull request,
then build and push the image to Docker Hub on merge to `main`.
Required secrets: `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`.

## Project structure

```text
app/            API code
tests/          automated tests
k8s/            Kubernetes manifests
reports/        security scan reports
Dockerfile, docker-compose.yml, prometheus.yml
.github/workflows/ci.yml
```