# 4. Solution Strategy

## Summary

The system is decomposed into three Python/FastAPI microservices, one per bounded context (Simulation, Command Parsing, Mission), and a React/TypeScript frontend served by nginx. All four processes run inside a single Docker container, managed by supervisord, and are built from one root multi-stage Dockerfile. nginx listens on port 8080, serves the compiled SPA as static files, and proxies API requests to the three uvicorn processes on loopback addresses (127.0.0.1:8000-8002). Because the SPA and the API share the same origin, no CORS configuration is needed. Services communicate through synchronous REST over HTTP/JSON only; no message broker or event bus is used. The domain core of each service has no dependency on FastAPI, keeping it fully unit-testable in isolation.

## Mapping of Quality Goals to Approaches

| Quality Goal | Approach |
|-------------|----------|
| **Correctness** | Domain logic (plateau, rover, command execution, collision detection) is implemented as pure Python value objects, covered by unit tests written before the production code (TDD). No business rules live in HTTP handlers. |
| **Usability** | A React SPA renders a live grid that updates after every command. Step-by-step replay is driven client-side from the full step history returned by the Mission Service. |
| **Testability** | Each service's domain core has zero framework dependencies and is exercised with plain `pytest`. FastAPI handlers are covered by integration tests using the built-in `TestClient`. React components are covered by unit tests using Vitest and React Testing Library. See ADR-007. |
| **Simplicity** | A single `docker build` + `docker run` starts the whole system. In-memory state removes any database setup. No auth layer, no message broker, no cloud services. supervisord manages all processes inside the container. |
| **Extensibility** | The domain model uses a command-dispatch pattern: each command letter maps to a handler function. Adding a new command type requires only a new handler with no changes to the dispatcher or the HTTP layer. |

## Key Technology Decisions

Each decision is backed by an ADR in Chapter 9.

| Decision | Choice | ADR |
|----------|--------|-----|
| Backend language and runtime | Python 3.12+ | ADR-001 |
| Backend web framework | FastAPI | ADR-002 |
| Frontend language and framework | React with TypeScript | ADR-003 |
| Local deployment | Single Docker container, supervisord, root multi-stage Dockerfile | ADR-011 |
| State management | In-process memory (Python dict) per service | ADR-005 |
| API style | REST over HTTP/JSON | ADR-006 |
| Testing strategy | pytest, FastAPI TestClient, Vitest, React Testing Library | ADR-007 |
| Architectural style | Microservices, one per bounded context | ADR-008 |
| Inter-service communication | Synchronous REST only; no message broker | ADR-009 |

## Architectural Patterns

| Pattern | Where applied |
|---------|--------------|
| **Microservices** | The backend is decomposed into three independently deployable services: **Simulation Service** (plateau grid, rover state, boundary enforcement), **Command Service** (translating raw command strings into domain operations), and **Mission Service** (orchestrating a full mission, tracking step history, holding session state). Each runs as its own uvicorn process inside the single Docker container with its own in-memory store. |
| **Single container with supervisord** | One Docker image built from the root multi-stage Dockerfile. At runtime, supervisord starts and supervises nginx (port 8080) and three uvicorn processes (ports 8000-8002 on 127.0.0.1). nginx serves the compiled SPA and proxies `/api/v1/session*` to `127.0.0.1:8000`, `/api/v1/commands*` to `127.0.0.1:8001`, and `/api/v1/simulation*` to `127.0.0.1:8002`. All process logs are forwarded to stdout so they are visible via `docker logs`. |
| **Same-origin, no CORS** | The SPA is served by the same nginx instance that proxies the API, so the browser sees one origin. No CORS headers or configuration are needed. |
| **Layered architecture with inward dependencies** | Inside each service: Interface layer (HTTP handlers) depends on the Application layer, which depends on the Domain layer. The Domain layer has no outward dependencies. |
| **Domain-Driven Design** | Bounded contexts drive service boundaries. Each context has its own model, ubiquitous language and data store. Chapter 5 details each context. |
| **Single-page application** | Frontend: React SPA fetches data via the reverse proxy; no server-side rendering. |
| **Command pattern** | Domain: `L`, `R`, `M` letters are dispatched to individual command handlers within the Command Service. |
| **In-memory repository** | Application layer of Mission Service: a process-scoped dictionary holds the single active session (plateau + rovers + history). |
