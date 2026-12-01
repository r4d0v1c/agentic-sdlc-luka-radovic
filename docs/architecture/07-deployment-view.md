# 7. Deployment View

## 7.1 Infrastructure

The entire system is packaged as a single Docker image built from the root multi-stage `Dockerfile`. Running the image with `docker run -p 8080:8080 mars-rover` starts all processes inside one container. There is no cloud, no Kubernetes, and no paid infrastructure.

```
docker build -t mars-rover .
docker run -p 8080:8080 mars-rover
```

The player opens `http://localhost:8080` to access the UI and the API.

![C4 Deployment](diagrams/c4-deployment.svg)

### Processes inside the container

supervisord is the container's PID 1. It starts the following processes and restarts any that crash:

| Process | Listens on | Description |
|---------|-----------|-------------|
| nginx | 0.0.0.0:8080 (published to host) | Serves the compiled React SPA as static files; proxies API requests to the three uvicorn processes |
| uvicorn (Mission Service) | 127.0.0.1:8000 | FastAPI application; orchestrates missions; holds in-memory session state |
| uvicorn (Command Service) | 127.0.0.1:8001 | FastAPI application; parses command strings into Operation lists; stateless |
| uvicorn (Simulation Service) | 127.0.0.1:8002 | FastAPI application; applies a single Operation to a Rover; stateless |

The three uvicorn processes bind to the loopback address `127.0.0.1` and are not reachable from outside the container. All external traffic enters through nginx on port 8080.

### nginx routing rules

| URL prefix | Proxied to |
|------------|-----------|
| `/api/v1/session*` | `http://127.0.0.1:8000` |
| `/api/v1/commands*` | `http://127.0.0.1:8001` |
| `/api/v1/simulation*` | `http://127.0.0.1:8002` |
| `/*` (all other paths) | Serve static files from the compiled React SPA |

Because the SPA and the API are served from the same origin, no CORS headers are needed.

### Multi-stage Dockerfile structure

| Stage | Base image | Purpose |
|-------|-----------|---------|
| `frontend-build` | `node:20-alpine` | Installs npm dependencies and compiles the React SPA to a static bundle |
| `frontend-test` | `node:20-alpine` | Installs npm dependencies and runs `vitest run` |
| `test` | `python:3.12-slim` | Installs all Python dependencies from root `requirements.txt` and runs `pytest tests/ -m "not contract"` |
| `runtime` (default) | `python:3.12-slim` | Copies the compiled frontend bundle and backend source; installs nginx and supervisord; exposes port 8080; CMD starts supervisord |

The `test` stage is used by CI to verify the Python test suite: `docker build --target test -t mars-rover-test . && docker run --rm mars-rover-test`. The `frontend-test` stage runs the frontend tests: `docker build --target frontend-test -t mars-rover-frontend-test . && docker run --rm mars-rover-frontend-test`. The default `docker build` produces the `runtime` stage.

---

## 7.2 Environments

| Environment | Description | How to run |
|-------------|-------------|-----------|
| **Local run** | Full system in one container | `docker build -t mars-rover . && docker run -p 8080:8080 mars-rover` |
| **CI / Python test run** | Python unit and integration tests only, no nginx or frontend | `docker build --target test -t mars-rover-test . && docker run --rm mars-rover-test` |
| **CI / Frontend test run** | Frontend tests only, no backend | `docker build --target frontend-test -t mars-rover-frontend-test . && docker run --rm mars-rover-frontend-test` |
| **End-to-end / contract test run** | Contract and end-to-end tests against the running container | `docker run -d -p 8080:8080 mars-rover`, then `pytest tests/contract -m contract` with `GATEWAY_URL=http://localhost:8080` |
| **Local development (native)** | Backend services started directly with uvicorn; frontend with Vite dev server | `uvicorn src.mission.app:app --port 8000`, `uvicorn src.command.app:app --port 8001`, `uvicorn src.simulation.app:app --port 8002`; `npm run dev` in `frontend/` |

There is no staging or production environment; the system is local-only by constraint (Chapter 2).

---

## 7.3 Microservice-to-process mapping

| Bounded context | Microservice | Process inside container | Source location | Test location |
|----------------|-------------|--------------------------|-----------------|---------------|
| Mission | Mission Service | uvicorn on 127.0.0.1:8000 | `src/mission/` | `tests/mission/` |
| Command Parsing | Command Service | uvicorn on 127.0.0.1:8001 | `src/command/` | `tests/command/` |
| Simulation | Simulation Service | uvicorn on 127.0.0.1:8002 | `src/simulation/` | `tests/simulation/` |
| N/A | Frontend (compiled bundle) | nginx static files | `frontend/src/` | `frontend/src/` (co-located Vitest tests) |

Each service's source code at `src/<service>/` is copied into both the `test` and `runtime` stages. All three services share one root `requirements.txt`; both stages install from it. The `test` stage also copies the `tests/` directory and runs `pytest tests/ -m "not contract"` as its CMD.
