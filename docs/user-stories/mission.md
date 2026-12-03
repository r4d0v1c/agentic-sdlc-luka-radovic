# Mission User Stories

## MISSION-STORY-001: Create a Session

**Priority**: Core (20%)
**Features**: F-1 (Plateau configuration), F-2 (Rover deployment), F-6 (Visual grid)
**Architecture references**:
* Chapter 6.1 (06-runtime-view.md): Create Session, happy path and error case; step 3 states the Mission Service validates all positions are within the plateau
* Chapter 5.1 (05-building-block-view.md): Mission Service responsibility, `POST /api/v1/session` endpoint, `Session` aggregate root
* Chapter 5.2 (05-building-block-view.md): Mission Service components (API Router, Mission Service app, InMemorySessionRepository); Frontend components (Plateau Form, Grid View, App)
* Chapter 8.2 (08-cross-cutting-concepts.md): Input validation, `422 Unprocessable Entity`, `OVERLAPPING_ROVERS` error code
* Chapter 8.3 (08-cross-cutting-concepts.md): Error handling table; `OverlappingRoversError` -> 422

AS A Player
I WANT to define a plateau and place one or more rovers on it
SO THAT I can see the grid with all rovers at their starting positions and begin issuing commands

---

### Scenarios

#### SCENARIO 1: Create a session with two rovers on a plateau with upper-right corner 5 5

**Scenario ID**: MISSION-STORY-001-S1

**GIVEN**
* No active session exists
* The player enters plateau upper-right coordinates `5 5` (valid x: 0-5, valid y: 0-5; 36 cells total, Chapter 12 Glossary)
* The player enters Rover 0 at position `1 2` heading `N`
* The player enters Rover 1 at position `3 3` heading `E`

**WHEN**
* The player submits the Plateau Form

**THEN**
* Assumption: The Frontend sends `POST /api/v1/session` with body `{ "plateau": { "width": 5, "height": 5 }, "rovers": [{ "x": 1, "y": 2, "heading": "N" }, { "x": 3, "y": 3, "heading": "E" }] }` to the API Gateway (Chapter 6.1 step 2 gives `{ plateau, rovers }` only; field names `width`, `height`, `x`, `y`, `heading` are not specified by the architecture)
* Assumption: The Mission Service responds HTTP 200 with the confirmed session containing `plateau`, `rovers`, and `history: []` (Chapter 6.1 step 5 confirms the frontend receives the confirmed session; response field names and HTTP 200 are not specified by the architecture)
* The Grid View renders a 6x6 grid (36 cells, x in 0-5, y in 0-5) with Rover 0 at `(1,2)` facing `N` and Rover 1 at `(3,3)` facing `E` (Chapter 5.2: Grid View renders `(width+1) x (height+1)` cells)

---

#### SCENARIO 2: Create a session replacing an existing session

**Scenario ID**: MISSION-STORY-001-S2

**GIVEN**
* An active session already exists (plateau `3 3`, one rover at `0 0 N`)

**WHEN**
* A new session request with plateau `5 5` and Rover 0 at `1 2 N` is sent to `POST /api/v1/session` (in the UI the Plateau Form is locked while a session is active, so the player resets first, see MISSION-FE-001.1-S4 and MISSION-FE-001.1-S5)

**THEN**
* The Mission Service discards the previous session and saves the new one
* Assumption: The response contains the new session with `history: []` (response field name is not specified by the architecture)
* The Grid View shows only the new rover at `(1,2)` facing `N` on a 6x6 grid (x in 0-5, y in 0-5)

---

#### SCENARIO 3: Reject session creation when two rovers share the same initial cell

**Scenario ID**: MISSION-STORY-001-S3

**GIVEN**
* The player enters plateau `5 5`
* The player enters Rover 0 at `2 2 N` and Rover 1 at `2 2 E` (same cell)

**WHEN**
* The player submits the Plateau Form

**THEN**
* The Mission Service returns HTTP 422
* Assumption: Response body is `{ "error": "OVERLAPPING_ROVERS", "detail": "Two or more rovers share the same initial cell" }` (the error code `OVERLAPPING_ROVERS` is from Chapter 8.3; the `detail` message text is not specified by the architecture)
* No session is created or overwritten
* The Frontend displays the `detail` string from the error body

---

#### SCENARIO 4: Reject session creation when a rover is placed outside the plateau

**Scenario ID**: MISSION-STORY-001-S4

**GIVEN**
* The player enters plateau `3 3` (valid x: 0-3, valid y: 0-3; inclusive bounds per Chapter 12 Glossary)
* The player enters Rover 0 at `5 5 N` (x=5 exceeds width=3 and y=5 exceeds height=3)

**WHEN**
* The player submits the Plateau Form

**THEN**
* The Mission Service returns HTTP 422
* Assumption: Response body is `{ "error": "ROVER_OUT_OF_BOUNDS", "detail": "Rover 0 position (5, 5) is outside the plateau (3, 3)" }` (Chapter 6.1 step 3 states this validation exists; Chapter 8.3 does not define an error code or message for this case - **Gap**: no named exception, error code, or `detail` message is specified in the architecture for a rover placed outside the plateau at session creation; an ADR or Chapter 8.3 update should define them)
* No session is created
* The Frontend displays the `detail` string from the error body

---

### Frontend Stories

#### MISSION-FE-001.1: Plateau Form collects and submits plateau and rover data

**Parent**: MISSION-STORY-001
**Component**: Plateau Form (05-building-block-view.md, Chapter 5.2)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): Plateau Form responsibility; `Plateau Form -> API Client -> POST /api/v1/session`
* Chapter 8.3 (08-cross-cutting-concepts.md): Frontend API Client surfaces `detail` field on non-2xx responses

AS A Player
I WANT a form that accepts plateau dimensions and one or more rover placements with headings
SO THAT I can submit all configuration in a single action and receive immediate feedback on errors

##### SCENARIO 1: Plateau Form submits valid data

**Scenario ID**: MISSION-FE-001.1-S1

**GIVEN**
* The Plateau Form is rendered and empty

**WHEN**
* The player enters `5 5` for the plateau, `1 2 N` for Rover 0, and `3 3 E` for Rover 1 and clicks Submit

**THEN**
* Assumption: The API Client is called with `POST /api/v1/session` and body `{ "plateau": { "width": 5, "height": 5 }, "rovers": [{ "x": 1, "y": 2, "heading": "N" }, { "x": 3, "y": 3, "heading": "E" }] }` (field names are not specified by the architecture; Chapter 6.1 step 2 gives `{ plateau, rovers }` only)
* The Grid View receives the confirmed rover states as props and renders two rover icons

##### SCENARIO 2: Plateau Form displays error when two rovers share the same cell

**Scenario ID**: MISSION-FE-001.1-S2

**GIVEN**
* The Plateau Form is rendered

**WHEN**
* The player submits two rovers at the same cell and the API Client returns a 422 response with `{ "error": "OVERLAPPING_ROVERS", "detail": "Two or more rovers share the same initial cell" }`

**THEN**
* The Plateau Form displays the text "Two or more rovers share the same initial cell"
* The form remains open and the player can correct the input

##### SCENARIO 3: Plateau Form displays error when a rover is placed outside the plateau

**Scenario ID**: MISSION-FE-001.1-S3

**GIVEN**
* The Plateau Form is rendered

**WHEN**
* The player submits Rover 0 at `5 5 N` with plateau `3 3` and the API Client returns a 422 response with Assumption: `{ "error": "ROVER_OUT_OF_BOUNDS", "detail": "Rover 0 position (5, 5) is outside the plateau (3, 3)" }` (error code and message are not defined by the architecture - Gap: see MISSION-STORY-001-S4)

**THEN**
* The Plateau Form displays the detail string from the error body
* The form remains open and the player can correct the input

##### SCENARIO 4: Plateau Form is locked while a session is active

**Scenario ID**: MISSION-FE-001.1-S4

**GIVEN**
* The Plateau Form is rendered for an active session

**WHEN**
* The player looks at the form

**THEN**
* The plateau and rover inputs, "Add rover" and "Create session" are disabled, so no rover can be added to the active session
* The form shows the hint "Reset the session to start a new mission"

##### SCENARIO 5: Reset unlocks the Plateau Form for a new mission

**Scenario ID**: MISSION-FE-001.1-S5

**GIVEN**
* The player created a session with plateau `5 5` and Rover 0 at `1 2 N`, so the Plateau Form is locked

**WHEN**
* The player clicks "Reset session" and the API Client call returns successfully

**THEN**
* The plateau and rover inputs, "Add rover" and "Create session" are enabled again
* The player can create a new session

##### SCENARIO 6: Reloading the page keeps an active session and its lock

**Scenario ID**: MISSION-FE-001.1-S6

**GIVEN**
* The player created a session with plateau `5 5` and Rover 0 at `1 2 N`, then sent `M` to Rover 0
* Assumption: the browser remembers the plateau of the created session in `localStorage`, because `GET /api/v1/session/history` returns `initial_rovers` and `history` but not the plateau (Chapter 6.5)

**WHEN**
* The player reloads the page or opens the app in a new tab, and `GET /api/v1/session/history` answers HTTP 200

**THEN**
* The Grid View shows the plateau `5 5` with Rover 0 at `(1,3)` facing `N`, derived from `initial_rovers` and `history`
* The Plateau Form is locked as in MISSION-FE-001.1-S4

##### SCENARIO 7: Reloading after the session is gone opens the Plateau Form

**Scenario ID**: MISSION-FE-001.1-S7

**GIVEN**
* The browser remembers the plateau of an earlier session, but the server no longer has it (for example after a container restart)

**WHEN**
* The player reloads the page and `GET /api/v1/session/history` answers HTTP 404

**THEN**
* No grid is shown and the Plateau Form is enabled
* The remembered plateau is forgotten

---

#### MISSION-FE-001.2: Grid View renders the plateau grid with rover icons at initial positions

**Parent**: MISSION-STORY-001
**Component**: Grid View (05-building-block-view.md, Chapter 5.2)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): Grid View renders `(width+1) x (height+1)` cells; bounds inclusive: x in 0..width, y in 0..height; purely presentational, renders from props passed by App
* Chapter 6.1 (06-runtime-view.md): Frontend renders plateau grid with rover icons at step 0 after session creation
* Chapter 12 (12-glossary.md): Plateau of `5 5` has 36 cells (x in 0-5, y in 0-5)

AS A Player
I WANT the plateau grid to show all rovers at their starting positions and headings after the session is created
SO THAT I can verify the placement is correct before issuing commands

##### SCENARIO 1: Grid View renders initial rover positions on a plateau 5 5

**Scenario ID**: MISSION-FE-001.2-S1

**GIVEN**
* App state contains plateau `5 5`, Rover 0 at `(1,2)` heading `N`, Rover 1 at `(3,3)` heading `E`

**WHEN**
* Grid View renders with those props

**THEN**
* A 6x6 grid (36 cells, x in 0-5, y in 0-5) is visible, because `(width+1) x (height+1)` = `6x6` for plateau `5 5` (Chapter 5.2)
* Rover 0 icon appears in cell `(1,2)` oriented northward
* Rover 1 icon appears in cell `(3,3)` oriented eastward
* No other rover icons are present

##### SCENARIO 2: Grid View renders a single-rover session on a plateau 3 3

**Scenario ID**: MISSION-FE-001.2-S2

**GIVEN**
* App state contains plateau `3 3`, one rover at `(0,0)` heading `S`

**WHEN**
* Grid View renders with those props

**THEN**
* A 4x4 grid (16 cells, x in 0-3, y in 0-3) is visible, because `(width+1) x (height+1)` = `4x4` for plateau `3 3` (Chapter 5.2)
* One rover icon appears in cell `(0,0)` oriented southward

---

### Backend Stories

#### MISSION-BE-001.1: Mission Service creates and stores a new session

**Parent**: MISSION-STORY-001
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): Mission Service (app) orchestration; InMemorySessionRepository `save()`; `Session` aggregate root with `plateau`, `initial_rovers`, `rovers`, `history`
* Chapter 6.1 (06-runtime-view.md): Create Session walkthrough steps 3-5; step 3 states validation covers both overlap and out-of-bounds placement
* Chapter 8.2 (08-cross-cutting-concepts.md): Domain validation, `OverlappingRoversError`, `422`
* Chapter 8.3 (08-cross-cutting-concepts.md): Error handling table

AS A Developer
I WANT the Mission Service `POST /api/v1/session` endpoint to validate placement, create the Session aggregate, and store it via InMemorySessionRepository
SO THAT subsequent command and history requests operate on a consistent, correctly initialised session

##### SCENARIO 1: Endpoint creates session and returns confirmed state

**Scenario ID**: MISSION-BE-001.1-S1

**GIVEN**
* No active session in InMemorySessionRepository
* Assumption: Request body `{ "plateau": { "width": 5, "height": 5 }, "rovers": [{ "x": 1, "y": 2, "heading": "N" }, { "x": 3, "y": 3, "heading": "E" }] }` (field names are not specified by the architecture; Chapter 6.1 step 2 gives `{ plateau, rovers }` only)

**WHEN**
* `POST /api/v1/session` is called

**THEN**
* Assumption: HTTP 200 is returned (the architecture confirms the frontend receives a confirmed session in Chapter 6.1 step 5; the status code is not explicitly stated)
* Assumption: Response body contains `plateau`, `rovers` with two entries at the given positions and headings, and `history: []` (response field names are not specified by the architecture)
* InMemorySessionRepository stores a `Session` where `initial_rovers` equals `rovers` and `history` is empty

##### SCENARIO 2: Endpoint replaces existing session

**Scenario ID**: MISSION-BE-001.1-S2

**GIVEN**
* An active session exists in InMemorySessionRepository (plateau `3 3`, one rover at `0 0 N`)
* Assumption: Request body `{ "plateau": { "width": 5, "height": 5 }, "rovers": [{ "x": 1, "y": 2, "heading": "N" }] }` (field names are not specified by the architecture)

**WHEN**
* `POST /api/v1/session` is called

**THEN**
* Assumption: HTTP 200 is returned
* The new session replaces the previous one; InMemorySessionRepository holds only the new session data

##### SCENARIO 3: Endpoint rejects overlapping initial placements

**Scenario ID**: MISSION-BE-001.1-S3

**GIVEN**
* Assumption: Request body `{ "plateau": { "width": 5, "height": 5 }, "rovers": [{ "x": 2, "y": 2, "heading": "N" }, { "x": 2, "y": 2, "heading": "E" }] }` (field names are not specified by the architecture)

**WHEN**
* `POST /api/v1/session` is called

**THEN**
* HTTP 422 is returned
* Assumption: Response body is `{ "error": "OVERLAPPING_ROVERS", "detail": "Two or more rovers share the same initial cell" }` (error code from Chapter 8.3; `detail` message text is not specified by the architecture)
* InMemorySessionRepository is not modified

##### SCENARIO 4: Endpoint rejects a rover placed outside the plateau

**Scenario ID**: MISSION-BE-001.1-S4

**GIVEN**
* Assumption: Request body `{ "plateau": { "width": 3, "height": 3 }, "rovers": [{ "x": 5, "y": 5, "heading": "N" }] }` (field names are not specified by the architecture)

**WHEN**
* `POST /api/v1/session` is called

**THEN**
* HTTP 422 is returned
* Assumption: Response body is `{ "error": "ROVER_OUT_OF_BOUNDS", "detail": "Rover 0 position (5, 5) is outside the plateau (3, 3)" }` (Chapter 6.1 step 3 defines this validation; Chapter 8.3 does not define an error code, exception class, or message for this case - **Gap**: no named exception (`RoverOutOfBoundsError` or similar), error code, or `detail` message is specified for a rover placed outside the plateau at session creation; Chapter 8.3 should be extended or an ADR added)
* InMemorySessionRepository is not modified

---

### Infrastructure Stories

#### MISSION-INFRA-001.1: Deploy the Mission Service inside the single container

**Parent**: MISSION-STORY-001
**Service**: Mission Service (uvicorn on `127.0.0.1:8000`)
**Architecture references**:
* Chapter 7.1 (07-deployment-view.md): Single Docker image; supervisord starts uvicorn (Mission Service) on `127.0.0.1:8000`; nginx on `0.0.0.0:8080` proxies `/api/v1/session*` to `http://127.0.0.1:8000`; `docker build -t mars-rover .` and `docker run -p 8080:8080 mars-rover`
* Chapter 7.3 (07-deployment-view.md): Source `src/mission/`, tests `tests/mission/`; root multi-stage Dockerfile; `runtime` stage is the default build target
* Chapter 8.5 (08-cross-cutting-concepts.md): `LOG_LEVEL` default `INFO`; `COMMAND_SERVICE_URL` default `http://127.0.0.1:8001`; `SIMULATION_SERVICE_URL` default `http://127.0.0.1:8002`; `UVICORN_HOST` default `127.0.0.1`; `UVICORN_PORT` default `8000`
* ADR-011 (09-architecture-decisions.md): Single-container deployment; supervisord as PID 1; Docker Compose removed; loopback binding keeps uvicorn unreachable from outside the container

AS A Developer
I WANT the Mission Service to run as a uvicorn process supervised by supervisord inside the single Docker container, bound to `127.0.0.1:8000`
SO THAT nginx can proxy `/api/v1/session*` to it and no port is exposed directly to the host

##### SCENARIO 1: Mission Service starts and is reachable through the gateway

**Scenario ID**: MISSION-INFRA-001.1-S1

**GIVEN**
* The root `Dockerfile` `runtime` stage is used (default target)
* Assumption: `supervisord.conf` starts uvicorn for Mission Service on `127.0.0.1:8000` with `LOG_LEVEL=INFO`, `COMMAND_SERVICE_URL=http://127.0.0.1:8001`, `SIMULATION_SERVICE_URL=http://127.0.0.1:8002` (Chapter 8.5 defaults)
* Assumption: Probe body `{ "plateau": { "width": 5, "height": 5 }, "rovers": [{ "x": 1, "y": 2, "heading": "N" }] }` (request field names are not specified by the architecture)

**WHEN**
* `docker build -t mars-rover .` completes with exit code 0
* `docker run -p 8080:8080 mars-rover` starts the container

**THEN**
* `POST http://localhost:8080/api/v1/session` with the probe body returns HTTP 200, confirming nginx proxies the request to the Mission Service successfully

##### SCENARIO 2: Mission Service port is not reachable from the host

**Scenario ID**: MISSION-INFRA-001.1-S2

**GIVEN**
* The container is running with only port 8080 published (`-p 8080:8080`)

**WHEN**
* A TCP connection is attempted to `localhost:8000` from the host machine

**THEN**
* The connection is refused, confirming the uvicorn process is bound to `127.0.0.1` inside the container and is not reachable externally (Chapter 7.1: "three uvicorn processes bind to the loopback address `127.0.0.1` and are not reachable from outside the container")

---

#### MISSION-INFRA-001.2: In-memory session data store (InMemorySessionRepository)

**Parent**: MISSION-STORY-001
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): InMemorySessionRepository, process-scoped Python dict; SessionRepository port (ABC)
* ADR-005 (09-architecture-decisions.md): In-process memory as the only state store; state lost on container restart is accepted

AS A Developer
I WANT the Mission Service to store the active session in a process-scoped Python dict via InMemorySessionRepository
SO THAT session state is available within a process lifetime with no external dependency, and the port allows a future adapter substitution

##### SCENARIO 1: Session persists within a running container

**Scenario ID**: MISSION-INFRA-001.2-S1

**GIVEN**
* The container is running (`docker run -p 8080:8080 mars-rover`)
* `POST http://localhost:8080/api/v1/session` has been called successfully with plateau `5 5` and one rover at `1 2 N`

**WHEN**
* `GET http://localhost:8080/api/v1/session/history` is called on the same running container

**THEN**
* HTTP 200 is returned
* The response body contains a step history that is an empty list (`[]`), confirming the session was stored and the history is empty after creation with no commands submitted

##### SCENARIO 2: Session is lost after container restart

**Scenario ID**: MISSION-INFRA-001.2-S2

**GIVEN**
* A session exists in the running container
* The container is stopped and a new one is started: `docker run -p 8080:8080 mars-rover`

**WHEN**
* `GET http://localhost:8080/api/v1/session/history` is called on the newly started container

**THEN**
* HTTP 404 is returned with `{ "error": "SESSION_NOT_FOUND" }`, confirming in-memory state does not survive restarts (accepted per ADR-005)

---

#### MISSION-INFRA-001.3: No event bus (synchronous REST only)

**Parent**: MISSION-STORY-001
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* ADR-009 (09-architecture-decisions.md): Synchronous REST for inter-service communication; no message broker
* ADR-011 (09-architecture-decisions.md): Single container; no Docker Compose; no broker process

Not applicable. ADR-009 explicitly rejects a message broker. The Mission Service communicates with Command Service and Simulation Service via synchronous HTTP/JSON only. No event bus, queue, or broker process exists in the container.

AS A Developer
I WANT to confirm that no message broker or event bus process is present in the running container
SO THAT the deployment stays within the four-process boundary (nginx, Mission, Command, Simulation) defined by ADR-011 and no asynchronous messaging is introduced

##### SCENARIO 1: Session creation involves no asynchronous messaging

**Scenario ID**: MISSION-INFRA-001.3-S1

**GIVEN**
* The container is running (`docker run -p 8080:8080 mars-rover`)

**WHEN**
* `POST http://localhost:8080/api/v1/session` is called with valid data

**THEN**
* The session creation response is returned synchronously within the same HTTP request-response cycle (HTTP 200 received by the caller)
* `docker logs <container>` shows no output from a broker process (no RabbitMQ, Kafka, or Redis log lines appear)

---

#### MISSION-INFRA-001.4: Logging and observability

**Parent**: MISSION-STORY-001
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 8.4 (08-cross-cutting-concepts.md): Logging policy; uvicorn access log and Mission Service application log to stdout; supervisord forwards every process log to stdout so all logs appear via `docker logs`; Mission Service logs "Session created/reset" at `INFO`; `LOG_LEVEL` env var (default `INFO`)
* ADR-011 (09-architecture-decisions.md): supervisord configured to redirect all process output to stdout; logs visible via `docker logs`

AS A Developer
I WANT the Mission Service to emit structured log lines to stdout for each request and each session lifecycle event
SO THAT I can observe system behaviour using `docker logs <container>` without any external tooling

**Gap**: The architecture (Chapters 5, 7, 8) does not define a `/health` endpoint for any service. No health endpoint is specified in this story. If one is required, an architecture change should be proposed and an ADR recorded.

##### SCENARIO 1: Session creation is logged at INFO level

**Scenario ID**: MISSION-INFRA-001.4-S1

**GIVEN**
* The container is running with `LOG_LEVEL=INFO` (default per Chapter 8.5)

**WHEN**
* `POST http://localhost:8080/api/v1/session` is called successfully

**THEN**
* `docker logs <container>` shows a uvicorn access log line containing `POST /api/v1/session` and status `200`
* An application-level `INFO` log line contains the text "Session created" (Chapter 8.4 specifies "Session created/reset"; no additional fields such as plateau dimensions or rover count are defined by the architecture)

##### SCENARIO 2: Log level is controlled by environment variable

**Scenario ID**: MISSION-INFRA-001.4-S2

**GIVEN**
* The container is started with `docker run -p 8080:8080 -e LOG_LEVEL=WARNING mars-rover`

**WHEN**
* `POST http://localhost:8080/api/v1/session` is called successfully

**THEN**
* `docker logs <container>` does not show `INFO`-level application log lines for the session creation event
* The uvicorn access log line is still present (uvicorn access log level is separate from the application log level)

---

#### MISSION-INFRA-001.5: Test execution in Docker

**Parent**: MISSION-STORY-001
**Service**: `mars-rover-test` image (built from root `Dockerfile`, `test` stage); `mars-rover-frontend-test` image (built from root `Dockerfile`, `frontend-test` stage)
**Architecture references**:
* Chapter 7.1 (07-deployment-view.md): Multi-stage Dockerfile; `test` stage runs `pytest tests/ -m "not contract"`; `frontend-test` stage runs `vitest run`; `runtime` stage is the default build target
* Chapter 7.2 (07-deployment-view.md): CI Python test run: `docker build --target test -t mars-rover-test . && docker run --rm mars-rover-test`; CI frontend test run: `docker build --target frontend-test -t mars-rover-frontend-test . && docker run --rm mars-rover-frontend-test`; end-to-end contract tests: `pytest tests/contract -m contract` with `GATEWAY_URL=http://localhost:8080` against a running container
* ADR-007 (09-architecture-decisions.md): pytest, FastAPI TestClient, Vitest, React Testing Library as the testing stack; amended by ADR-010
* ADR-010 (09-architecture-decisions.md): Root `src/` and `tests/` layout; all unit and in-process integration tests run via `docker run --rm mars-rover-test`; contract tests in `tests/contract/` excluded from the default run
* Chapter 8.6 (08-cross-cutting-concepts.md): Domain unit tests use `pytest`; service integration tests use `pytest` and FastAPI `TestClient`; contract tests run on demand; domain layer has no dependency on FastAPI, `httpx`, or infrastructure
* Chapter 10.1 (10-quality-requirements.md): Overall line coverage >= 80% per service (Testability measurable threshold)
* Chapter 10.2 (10-quality-requirements.md): QS-04 stimulus: `pytest tests/simulation/` with no Docker daemon; completes in under 5 seconds; zero imports of `fastapi`, `httpx`, or `docker` in domain test modules

AS A Developer
I WANT the root multi-stage Dockerfile `test` and `frontend-test` stages to run all tests when started with `docker run --rm mars-rover-test` and `docker run --rm mars-rover-frontend-test`
SO THAT the test suite is fully reproducible on any machine with Docker and no local Python or Node installation is required

##### SCENARIO 1: Python test stage builds and pytest runs successfully

**Scenario ID**: MISSION-INFRA-001.5-S1

**GIVEN**
* The root `Dockerfile` contains a `test` stage (base image `python:3.12-slim`) that installs from the root `requirements.txt` and runs `pytest tests/ -m "not contract"` as its CMD (Chapter 7.1)
* `src/` and `tests/` both exist in the repository

**WHEN**
* `docker build --target test -t mars-rover-test .` is run, then `docker run --rm mars-rover-test`

**THEN**
* The build completes with exit code 0
* pytest discovers tests under `tests/` and prints a summary line such as `N passed` where N >= 1
* The container exits with code 0
* No `ERROR` or `FAILED` lines appear in the pytest output

##### SCENARIO 2: Frontend test stage builds and Vitest runs successfully

**Scenario ID**: MISSION-INFRA-001.5-S2

**GIVEN**
* The root `Dockerfile` contains a `frontend-test` stage (base image `node:20-alpine`) that installs npm dependencies and runs `vitest run` as its CMD (Chapter 7.1)
* `frontend/src/` contains at least one Vitest test file

**WHEN**
* `docker build --target frontend-test -t mars-rover-frontend-test .` is run, then `docker run --rm mars-rover-frontend-test`

**THEN**
* The build completes with exit code 0
* Vitest discovers frontend tests and prints a summary line showing at least 1 passing test
* The container exits with code 0

##### SCENARIO 3: Contract tests run against the running container

**Scenario ID**: MISSION-INFRA-001.5-S3

**GIVEN**
* The runtime container is started: `docker run -d -p 8080:8080 mars-rover`
* `tests/contract/` contains at least one test file marked with the pytest marker `contract`

**WHEN**
* `pytest tests/contract -m contract` is run with `GATEWAY_URL=http://localhost:8080`

**THEN**
* All contract tests pass and pytest exits with code 0
* The contract tests confirm that `POST http://localhost:8080/api/v1/session` returns HTTP 200 for valid input

---

### Implementation Order

1. MISSION-INFRA-001.1: Configure the Mission Service uvicorn process in `supervisord.conf` and the root `Dockerfile` `runtime` stage; verify nginx proxies `/api/v1/session*` to `127.0.0.1:8000`
2. MISSION-INFRA-001.2: Implement InMemorySessionRepository and SessionRepository port
3. MISSION-INFRA-001.3: Confirm no event bus (verify `docker logs` output after session creation)
4. MISSION-INFRA-001.4: Configure logging and confirm `docker logs <container>` shows the expected lines
5. MISSION-INFRA-001.5: Confirm test execution in Docker (build `mars-rover-test` and `mars-rover-frontend-test` images, verify test runs exit with code 0, verify contract tests pass against the running container)
6. MISSION-BE-001.1: Implement `POST /api/v1/session` endpoint with domain validation (overlap and out-of-bounds)
7. MISSION-FE-001.1: Implement Plateau Form with API Client call and error display (overlap, out-of-bounds), locked while a session is active, also after a reload
8. MISSION-FE-001.2: Implement Grid View rendering initial rover positions as a `(width+1) x (height+1)` inclusive grid
9. MISSION-STORY-001 end-to-end verification: Player submits Plateau Form, Mission Service creates session, Grid View renders a 6x6 grid with rovers at initial positions for plateau `5 5` (MISSION-STORY-001-S1)

---

## MISSION-STORY-003: Step-by-Step Replay

**Priority**: Supporting (80%)
**Features**: F-7 (Step-by-step replay), F-5 (State reporting), F-6 (Visual grid)
**Architecture references**:
* Chapter 6.5 (06-runtime-view.md): Step-by-Step Replay, full walkthrough steps 1-6
* Chapter 5.1 (05-building-block-view.md): Mission Service; `GET /api/v1/session/history` endpoint; `Session` aggregate with `initial_rovers` and `history`
* Chapter 5.2 (05-building-block-view.md): Frontend components (App, Grid View, Replay Controls, API Client); `Replay Controls -> App` increments/decrements cursor; App derives display state from history at cursor index; Grid View purely presentational
* Chapter 5, Step History Contract (05-building-block-view.md): each `Step` carries full resulting state; Step 0 derived from `Session.initial_rovers`; rejected steps carry non-null `rejection`
* Chapter 8.3 (08-cross-cutting-concepts.md): `SessionNotFoundError` -> HTTP 404, error code `SESSION_NOT_FOUND`

AS A Player
I WANT to replay my rover commands one step at a time after submitting them
SO THAT I can observe each move in sequence and see exactly where and why any rejected move failed

---

### Scenarios

#### SCENARIO 1: Player replays the official kata sample step by step

**Scenario ID**: MISSION-STORY-003-S1

**GIVEN**
* An active session exists with plateau `5 5` (valid x: 0-5, y: 0-5; 36 cells, Chapter 12 Glossary), Rover 0 at `1 2 N`, Rover 1 at `3 3 E`
* Commands `LMLMLMLMM` have been submitted for Rover 0 (9 steps, all `rejection: null`, final state `1 3 N`)
* Commands `MMRMMRMRRM` have been submitted for Rover 1 (10 steps, all `rejection: null`, final state `5 1 E`)

**WHEN**
* The player clicks "Replay"

**THEN**
* The Frontend fetches `GET /api/v1/session/history` and receives `initial_rovers` and a 19-step history (Chapter 6.5 steps 1-2)
* The replay cursor is set to 0; the Grid View renders Rover 0 at `(1,2)` facing `N` and Rover 1 at `(3,3)` facing `E` (the state before any command ran, derived from `initial_rovers`, Chapter 6.5 step 3)
* After 9 "Next Step" clicks for Rover 0's commands the Grid View renders Rover 0 at `(1,3)` facing `N` (Chapter 1.1 kata result)
* After a further 10 "Next Step" clicks for Rover 1's commands the Grid View renders Rover 1 at `(5,1)` facing `E` (Chapter 1.1 kata result)
* No additional backend calls are made during stepping (Chapter 6.5 step 4)

---

#### SCENARIO 2: "Previous Step" decrements the cursor and re-derives grid state

**Scenario ID**: MISSION-STORY-003-S2

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `2 2 N`
* Command `MM` has been submitted for Rover 0 (2 steps: step 1 Rover 0 at `2 3 N`, step 2 Rover 0 at `2 4 N`)
* The player has fetched history and stepped the cursor forward to step 2 (Grid View shows Rover 0 at `(2,4)`)

**WHEN**
* The player clicks "Previous Step"

**THEN**
* The replay cursor decrements to 1
* The Grid View re-derives state from `history[0]` and renders Rover 0 at `(2,3)` facing `N` (Chapter 6.5 step 6)
* No additional backend calls are made

---

#### SCENARIO 3: Rejected step is shown with its visual indicator during replay

**Scenario ID**: MISSION-STORY-003-S3

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `0 0 S`
* Command `M` has been submitted for Rover 0 (1 step, `rejection: "OUT_OF_BOUNDS"`, Rover 0 stays at `0 0 S`)
* The player has fetched history and the cursor is at step 0 (Grid View shows initial positions)

**WHEN**
* The player clicks "Next Step"

**THEN**
* The replay cursor increments to 1
* The Grid View renders Rover 0 at `(0,0)` facing `S` (position unchanged because the move was rejected)
* The step is shown with an out-of-bounds indicator (Chapter 6.5 step 5)
* No additional backend calls are made

---

#### SCENARIO 4: Fetching history when no session exists returns 404

**Scenario ID**: MISSION-STORY-003-S4

**GIVEN**
* No active session exists

**WHEN**
* The player clicks "Replay" and the Frontend sends `GET /api/v1/session/history`

**THEN**
* The Mission Service returns HTTP 404 with `{ "error": "SESSION_NOT_FOUND" }` (Chapter 8.3)
* The Frontend displays the error to the player
* No replay cursor or history state is set

---

### Frontend Stories

#### MISSION-FE-003.1: Replay Controls step the cursor forward and backward through the history

**Parent**: MISSION-STORY-003
**Component**: Replay Controls, App (05-building-block-view.md, Chapter 5.2)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): Replay Controls responsibility; cursor increments/decrements lifted to App; App recomputes display state for Grid View from `history[cursor]`; `Replay Controls -> App` via cursor-change callbacks
* Chapter 6.5 (06-runtime-view.md): steps 3-6; replay is entirely client-side after history fetch; no further network calls during stepping

AS A Player
I WANT "Next Step" and "Previous Step" controls that move through the history one step at a time
SO THAT I can observe each move on the grid without any additional page loads

##### SCENARIO 1: "Next Step" increments cursor and Grid View updates

**Scenario ID**: MISSION-FE-003.1-S1

**GIVEN**
* App state contains plateau `5 5`, `initial_rovers` with Rover 0 at `1 2 N`, history with 2 steps (step 0: Rover 0 at `1 2 W`; step 1: Rover 0 at `0 2 W`), and cursor at 0

**WHEN**
* The player clicks "Next Step"

**THEN**
* The cursor increments to 1
* App recomputes display state from `history[0]` and passes Rover 0 at `(1,2)` facing `W` to Grid View
* No API call is made (Chapter 6.5 step 4)

##### SCENARIO 2: "Previous Step" at cursor 0 is disabled

**Scenario ID**: MISSION-FE-003.1-S2

**GIVEN**
* App state has the replay cursor at 0 (showing initial positions from `initial_rovers`)

**WHEN**
* Replay Controls renders with cursor at 0

**THEN**
* The "Previous Step" button is disabled (Assumption: the architecture does not specify button disabled state explicitly; this is a usability requirement inferred from Chapter 1.2 Usability goal and Chapter 6.5 step 6 - flagged as a gap if explicit UI specification is needed)
* Clicking it does not change the cursor or trigger an API call

##### SCENARIO 3: "Next Step" at the last step is disabled

**Scenario ID**: MISSION-FE-003.1-S3

**GIVEN**
* App state has a history of 3 steps and the cursor is at 3 (last step)

**WHEN**
* Replay Controls renders with cursor at the last step

**THEN**
* The "Next Step" button is disabled (same gap as MISSION-FE-003.1-S2)
* Clicking it does not change the cursor

---

#### MISSION-FE-003.2: API Client fetches history and App initialises replay cursor

**Parent**: MISSION-STORY-003
**Component**: App, API Client (05-building-block-view.md, Chapter 5.2)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): `App -> Replay Controls`; App manages `full step history` and `replay cursor`; API Client centralises all fetch calls; `GET /api/v1/session/history`
* Chapter 6.5 (06-runtime-view.md): step 1 (Frontend fetches `GET /api/v1/session/history`); step 2 (Mission Service returns `{ initial_rovers, history }`); step 3 (cursor set to 0, Grid View renders from `initial_rovers`)
* Chapter 8.3 (08-cross-cutting-concepts.md): API Client surfaces `detail` on non-2xx; `SESSION_NOT_FOUND` -> 404

AS A Player
I WANT the replay to start automatically at the initial rover positions when I click "Replay"
SO THAT I see the full journey from the beginning without having to manually scroll back

##### SCENARIO 1: Fetching history sets cursor to 0 and Grid View shows initial positions

**Scenario ID**: MISSION-FE-003.2-S1

**GIVEN**
* App state has an active session with plateau `5 5`, Rover 0 at `1 2 N`, Rover 1 at `3 3 E`
* Assumption: `GET /api/v1/session/history` returns `{ "initial_rovers": [{ "x": 1, "y": 2, "heading": "N" }, { "x": 3, "y": 3, "heading": "E" }], "history": [...] }` (response field names not specified by the architecture; Chapter 6.5 step 2 gives `{ initial_rovers, history }`)

**WHEN**
* The player clicks "Replay" and the API Client calls `GET /api/v1/session/history`

**THEN**
* App stores the history and sets the cursor to 0 (Chapter 6.5 step 3)
* Grid View renders Rover 0 at `(1,2)` facing `N` and Rover 1 at `(3,3)` facing `E`, derived from `initial_rovers`

##### SCENARIO 2: API Client displays SESSION_NOT_FOUND error when no session exists

**Scenario ID**: MISSION-FE-003.2-S2

**GIVEN**
* No active session exists

**WHEN**
* The player clicks "Replay" and the API Client receives HTTP 404 with `{ "error": "SESSION_NOT_FOUND" }`

**THEN**
* The Frontend displays the error to the player (Chapter 8.3: API Client surfaces `detail` on non-2xx)
* No replay cursor or history state is set in App

---

### Backend Stories

#### MISSION-BE-003.1: Mission Service returns session history via GET /api/v1/session/history

**Parent**: MISSION-STORY-003
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 5.1 (05-building-block-view.md): `GET /api/v1/session/history` endpoint; returns full step history for the active session
* Chapter 5.2 (05-building-block-view.md): Mission Service (app) loads session via `SessionRepository.load()`; `Session` aggregate: `initial_rovers`, `history: list[Step]`
* Chapter 5, Step History Contract (05-building-block-view.md): response contains `initial_rovers` and `history`; each `Step` carries `rover_index`, `operation`, `resulting_position`, `resulting_heading`, `rejection`
* Chapter 6.5 (06-runtime-view.md): step 2 - Mission Service loads session and returns `{ initial_rovers, history }`
* Chapter 8.3 (08-cross-cutting-concepts.md): `SessionNotFoundError` -> HTTP 404, error code `SESSION_NOT_FOUND`

AS A Developer
I WANT `GET /api/v1/session/history` to load the active session and return `initial_rovers` and the full `history` list
SO THAT the Frontend can drive step-by-step replay entirely client-side with no further backend calls

##### SCENARIO 1: Returns initial_rovers and empty history after session creation

**Scenario ID**: MISSION-BE-003.1-S1

**GIVEN**
* An active session in InMemorySessionRepository with plateau `5 5`, Rover 0 at `1 2 N`, Rover 1 at `3 3 E`; no commands submitted yet

**WHEN**
* `GET http://localhost:8080/api/v1/session/history` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body contains `initial_rovers` with two entries (`1 2 N` and `3 3 E`) and `history: []` (Chapter 6.5 step 2; response field names not specified by the architecture)

##### SCENARIO 2: Returns full step history after commands have been submitted

**Scenario ID**: MISSION-BE-003.1-S2

**GIVEN**
* An active session with plateau `5 5`, Rover 0 at `1 2 N`; command `LMLMLMLMM` has been submitted for Rover 0 (9 steps recorded)

**WHEN**
* `GET http://localhost:8080/api/v1/session/history` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body contains `initial_rovers` with Rover 0 at `1 2 N` and `history` with exactly 9 `Step` records; the final step has `resulting_position: { x: 1, y: 3 }`, `resulting_heading: "N"`, `rejection: null` (kata result, Chapter 1.1)

##### SCENARIO 3: Returns history including rejected steps

**Scenario ID**: MISSION-BE-003.1-S3

**GIVEN**
* An active session with plateau `5 5`, Rover 0 at `0 0 S`; command `M` has been submitted for Rover 0 (1 step, `rejection: "OUT_OF_BOUNDS"`)

**WHEN**
* `GET http://localhost:8080/api/v1/session/history` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body contains `history` with 1 `Step` record where `rejection` is `"OUT_OF_BOUNDS"` and `resulting_position: { x: 0, y: 0 }` (rover unchanged, Chapter 5, Rejected-Move Behaviour)

##### SCENARIO 4: Returns 404 when no active session exists

**Scenario ID**: MISSION-BE-003.1-S4

**GIVEN**
* No active session in InMemorySessionRepository

**WHEN**
* `GET http://localhost:8080/api/v1/session/history` is called

**THEN**
* HTTP 404 is returned with `{ "error": "SESSION_NOT_FOUND" }` (Chapter 8.3)

---

### Infrastructure Stories

MISSION-STORY-003 uses the Mission Service process defined in MISSION-INFRA-001.1, the InMemorySessionRepository defined in MISSION-INFRA-001.2, and the test execution stages defined in MISSION-INFRA-001.5. No new deployment, data-store, event-bus, or test-execution sub-stories are needed. The sub-story below covers logging observability specific to the history endpoint.

#### MISSION-INFRA-003.1: Mission Service history endpoint is observable via docker logs

**Parent**: MISSION-STORY-003
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 8.4 (08-cross-cutting-concepts.md): All FastAPI services log incoming request method and path, response status, and latency via uvicorn access log to stdout; supervisord forwards all process output to stdout; observable via `docker logs`; `LOG_LEVEL` env var (default `INFO`)
* ADR-011 (09-architecture-decisions.md): supervisord configured to redirect all process output to stdout; logs visible via `docker logs`
* Chapter 5.1 (05-building-block-view.md): `GET /api/v1/session/history` endpoint

AS A Developer
I WANT `GET /api/v1/session/history` requests to appear in the uvicorn access log
SO THAT I can confirm history fetches are reaching the Mission Service using `docker logs <container>`

##### SCENARIO 1: History fetch is logged with status 200

**Scenario ID**: MISSION-INFRA-003.1-S1

**GIVEN**
* The container is running with `LOG_LEVEL=INFO` (default per Chapter 8.5)
* Assumption: An active session exists (created with `POST http://localhost:8080/api/v1/session`; the actual session content is not required for the log observation)

**WHEN**
* `GET http://localhost:8080/api/v1/session/history` is called and returns HTTP 200

**THEN**
* `docker logs <container>` shows a uvicorn access log line containing `GET /api/v1/session/history` and status `200` (Chapter 8.4)

##### SCENARIO 2: History fetch with no session is logged with status 404

**Scenario ID**: MISSION-INFRA-003.1-S2

**GIVEN**
* The container is running with `LOG_LEVEL=INFO`
* No active session exists in InMemorySessionRepository

**WHEN**
* `GET http://localhost:8080/api/v1/session/history` is called and returns HTTP 404

**THEN**
* `docker logs <container>` shows a uvicorn access log line containing `GET /api/v1/session/history` and status `404`

---

### Implementation Order

1. MISSION-INFRA-003.1: Confirm `GET /api/v1/session/history` requests appear in `docker logs <container>` with the correct status codes (Assumption: test with a container where the endpoint exists but returns a stubbed response; no new configuration beyond MISSION-INFRA-001.4)
2. MISSION-BE-003.1: Implement `GET /api/v1/session/history` on the Mission Service: load session via `SessionRepository.load()`, return `initial_rovers` and `history`; return 404 on `SessionNotFoundError`
3. MISSION-FE-003.2: Implement the API Client `GET /api/v1/session/history` call; App stores history and sets cursor to 0 on success; surfaces `SESSION_NOT_FOUND` error on 404
4. MISSION-FE-003.1: Implement Replay Controls with "Next Step" and "Previous Step" buttons; App recomputes Grid View props from `history[cursor]` with no further network calls
5. MISSION-STORY-003 end-to-end verification: Player submits the kata commands, clicks "Replay", steps through all 19 steps for plateau `5 5` with Rover 0 (`1 2 N` + `LMLMLMLMM` = `1 3 N`) and Rover 1 (`3 3 E` + `MMRMMRMRRM` = `5 1 E`); "Previous Step" at cursor 0 is disabled; no additional backend calls are made during stepping (MISSION-STORY-003-S1, MISSION-STORY-003-S2)

---

## MISSION-STORY-004: Reset the Session

**Priority**: Supporting (80%)
**Features**: F-1 (Plateau configuration), F-2 (Rover deployment)
**Gap**: No feature in Chapter 1.1 (F-1 through F-7) explicitly names a session reset. The `DELETE /api/v1/session` endpoint is defined in Chapter 5.1; this story is derived from that endpoint. If a dedicated feature number is added to Chapter 1.1, this story should be updated to cite it.
**Architecture references**:
* Chapter 5.1 (05-building-block-view.md): `DELETE /api/v1/session` endpoint; Mission Service responsibility
* Chapter 5.2 (05-building-block-view.md): Mission Service (app) and InMemorySessionRepository; Frontend App component owns plateau config, rover states, step history, and replay cursor
* Chapter 8.3 (08-cross-cutting-concepts.md): `SessionNotFoundError` -> HTTP 404, `SESSION_NOT_FOUND`; Mission Service logs "Session created/reset" at INFO (Chapter 8.4)
* Chapter 8.4 (08-cross-cutting-concepts.md): Mission Service logs "Session created/reset" at `INFO` level

AS A Player
I WANT to reset the active session so the plateau and all rover data are cleared
SO THAT I can start a completely fresh mission without restarting the application

---

### Scenarios

#### SCENARIO 1: Reset an active session - grid clears and new session can be created

**Scenario ID**: MISSION-STORY-004-S1

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `1 2 N`, Rover 1 at `3 3 E`
* Commands have been submitted and the step history is non-empty

**WHEN**
* The player triggers the reset action in the UI

**THEN**
* Assumption: The Frontend sends `DELETE /api/v1/session` to the API Gateway (Chapter 5.1 defines this endpoint; the architecture does not specify a request body or the exact UI trigger)
* Assumption: The Mission Service responds with HTTP 204 No Content (the architecture does not specify the success status code for `DELETE /api/v1/session` - **Gap**: Chapter 5.1 lists the endpoint but Chapter 8.3 does not define its success response code or body; HTTP 204 No Content is assumed throughout this story)
* The Grid View is blank: no plateau, no rover icons (App local state is cleared)
* The replay cursor is reset; Replay Controls are hidden or disabled
* The player can immediately create a new session via the Plateau Form

---

#### SCENARIO 2: Reset when no session exists returns 404

**Scenario ID**: MISSION-STORY-004-S2

**GIVEN**
* No active session exists in InMemorySessionRepository

**WHEN**
* Assumption: `DELETE /api/v1/session` is called

**THEN**
* The Mission Service returns HTTP 404 with `{ "error": "SESSION_NOT_FOUND" }` (Chapter 8.3: `SessionNotFoundError` -> 404, `SESSION_NOT_FOUND`)
* The Frontend displays the error to the player (Chapter 8.3: API Client surfaces `detail` on non-2xx)

---

#### SCENARIO 3: After reset, GET /api/v1/session/history returns 404

**Scenario ID**: MISSION-STORY-004-S3

**GIVEN**
* An active session existed and `DELETE /api/v1/session` has been called successfully

**WHEN**
* `GET http://localhost:8080/api/v1/session/history` is called

**THEN**
* HTTP 404 is returned with `{ "error": "SESSION_NOT_FOUND" }` (Chapter 8.3), confirming the session was fully removed from InMemorySessionRepository

---

#### SCENARIO 4: After reset, a new session can be created on a different plateau

**Scenario ID**: MISSION-STORY-004-S4

**GIVEN**
* A session with plateau `5 5` has been reset via `DELETE /api/v1/session`

**WHEN**
* The player creates a new session with plateau `3 3` and Rover 0 at `0 0 N`

**THEN**
* Assumption: `POST /api/v1/session` returns HTTP 200 with the new session (plateau `3 3`, Rover 0 at `0 0 N`, `history: []`)
* The Grid View renders a 4x4 grid (x in 0-3, y in 0-3; `(width+1) x (height+1)` = `4x4` for plateau `3 3`, Chapter 5.2) with Rover 0 at `(0,0)` facing `N`
* The previous session data is not present in the response

---

### Frontend Stories

#### MISSION-FE-004.1: Reset button clears App state and returns UI to initial state

**Parent**: MISSION-STORY-004
**Component**: App, API Client (05-building-block-view.md, Chapter 5.2)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): App owns plateau config, rover states, step history, and replay cursor; `API Client -> DELETE /api/v1/session`
* Chapter 8.3 (08-cross-cutting-concepts.md): API Client surfaces `detail` on non-2xx responses

AS A Player
I WANT a reset button that clears the grid and all session data in the UI
SO THAT the application returns to a blank state ready for a new mission

##### SCENARIO 1: Successful reset clears App state

**Scenario ID**: MISSION-FE-004.1-S1

**GIVEN**
* App state contains plateau `5 5`, two rovers, a non-empty step history, and a replay cursor at position 3
* Assumption: The API Client receives HTTP 204 No Content for `DELETE /api/v1/session` (success status code is assumed; see Gap in MISSION-STORY-004-S1)

**WHEN**
* The player clicks the reset button and the API Client call returns successfully

**THEN**
* App clears its plateau config, rover list, step history, and replay cursor
* Grid View receives empty props and renders no plateau grid and no rover icons
* Replay Controls are hidden or disabled (no history to step through)
* The Plateau Form is available for the player to configure a new session

##### SCENARIO 2: Reset when no session exists shows error to player

**Scenario ID**: MISSION-FE-004.1-S2

**GIVEN**
* No active session exists
* The API Client receives HTTP 404 with `{ "error": "SESSION_NOT_FOUND", "detail": "No active session" }` for `DELETE /api/v1/session` (Assumption: `detail` text is not specified by the architecture; `SESSION_NOT_FOUND` error code is from Chapter 8.3)

**WHEN**
* The player clicks the reset button

**THEN**
* The Frontend displays the `detail` string from the error body (Chapter 8.3)
* App state is not modified (there was no session to clear)

---

### Backend Stories

#### MISSION-BE-004.1: Mission Service deletes the active session via DELETE /api/v1/session

**Parent**: MISSION-STORY-004
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 5.1 (05-building-block-view.md): `DELETE /api/v1/session` endpoint
* Chapter 5.2 (05-building-block-view.md): Mission Service (app) calls `SessionRepository`; InMemorySessionRepository removes the active session entry from the process-scoped dict
* Chapter 8.3 (08-cross-cutting-concepts.md): `SessionNotFoundError` -> HTTP 404, `SESSION_NOT_FOUND`
* Chapter 8.4 (08-cross-cutting-concepts.md): Mission Service logs "Session created/reset" at `INFO`; the "reset" branch of this log line applies here

AS A Developer
I WANT `DELETE /api/v1/session` to remove the active session from InMemorySessionRepository and return a success response
SO THAT subsequent calls to `GET /api/v1/session/history` and `POST /api/v1/session/commands` correctly return 404 until a new session is created

**Depends on**: COMMAND-BE-001.2 (`POST /api/v1/session/commands` must exist for MISSION-BE-004.1-S3 to be testable end-to-end)

##### SCENARIO 1: Deleting an active session removes it from the repository

**Scenario ID**: MISSION-BE-004.1-S1

**GIVEN**
* An active session in InMemorySessionRepository with plateau `5 5`, Rover 0 at `1 2 N`, non-empty history

**WHEN**
* `DELETE http://localhost:8080/api/v1/session` is called

**THEN**
* Assumption: HTTP 204 No Content is returned with no body (Chapter 5.1 lists the endpoint; success status code not specified by the architecture - **Gap**: same as MISSION-STORY-004-S1)
* InMemorySessionRepository no longer contains an active session
* `GET http://localhost:8080/api/v1/session/history` subsequently returns HTTP 404 with `{ "error": "SESSION_NOT_FOUND" }` (Chapter 8.3)

##### SCENARIO 2: Deleting when no session exists returns 404

**Scenario ID**: MISSION-BE-004.1-S2

**GIVEN**
* No active session in InMemorySessionRepository

**WHEN**
* `DELETE http://localhost:8080/api/v1/session` is called

**THEN**
* HTTP 404 is returned with `{ "error": "SESSION_NOT_FOUND" }` (Chapter 8.3)
* InMemorySessionRepository is not modified

##### SCENARIO 3: After deletion, POST /api/v1/session/commands returns 404

**Scenario ID**: MISSION-BE-004.1-S3

**GIVEN**
* An active session has been deleted via `DELETE /api/v1/session`

**WHEN**
* Assumption: `POST http://localhost:8080/api/v1/session/commands` is called with `{ "rover_index": 0, "commands": "M" }`

**THEN**
* HTTP 404 is returned with `{ "error": "SESSION_NOT_FOUND" }` (Chapter 8.3), confirming the session was fully removed and command submission requires a new session

---

### Infrastructure Stories

MISSION-STORY-004 uses the Mission Service process defined in MISSION-INFRA-001.1, the InMemorySessionRepository defined in MISSION-INFRA-001.2, and the test execution stages defined in MISSION-INFRA-001.5. No new deployment, data-store, event-bus, or test-execution sub-stories are needed. The sub-story below covers logging observability specific to the reset endpoint.

#### MISSION-INFRA-004.1: DELETE /api/v1/session is observable via docker logs

**Parent**: MISSION-STORY-004
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 8.4 (08-cross-cutting-concepts.md): All FastAPI services log incoming request method and path, response status, and latency via uvicorn access log to stdout; Mission Service logs "Session created/reset" at `INFO`; supervisord forwards all process output to stdout; observable via `docker logs`
* ADR-011 (09-architecture-decisions.md): supervisord configured to redirect all process output to stdout; logs visible via `docker logs`
* Chapter 5.1 (05-building-block-view.md): `DELETE /api/v1/session` endpoint

AS A Developer
I WANT `DELETE /api/v1/session` requests and the Mission Service "Session reset" log line to appear in `docker logs <container>`
SO THAT I can confirm session deletions are reaching the Mission Service and being processed correctly

##### SCENARIO 1: Successful reset produces a uvicorn access log line and an INFO application log line

**Scenario ID**: MISSION-INFRA-004.1-S1

**GIVEN**
* The container is running with `LOG_LEVEL=INFO` (default per Chapter 8.5)
* Assumption: The Mission Service is configured (or its delete handler is stubbed) to accept `DELETE /api/v1/session` and return HTTP 204 (the actual domain logic is added in MISSION-BE-004.1; this GIVEN can be verified first with a FastAPI TestClient test that stubs the repository)

**WHEN**
* `DELETE http://localhost:8080/api/v1/session` is called and returns HTTP 204

**THEN**
* `docker logs <container>` shows a uvicorn access log line containing `DELETE /api/v1/session` and status `204`
* `docker logs <container>` shows an `INFO` application log line containing "Session reset" (Chapter 8.4 "Session created/reset")

##### SCENARIO 2: Reset with no session produces a uvicorn access log line with status 404

**Scenario ID**: MISSION-INFRA-004.1-S2

**GIVEN**
* The container is running with `LOG_LEVEL=INFO`
* No active session exists

**WHEN**
* `DELETE http://localhost:8080/api/v1/session` is called and returns HTTP 404

**THEN**
* `docker logs <container>` shows a uvicorn access log line containing `DELETE /api/v1/session` and status `404`

---

### Implementation Order

**Prerequisite**: COMMAND-BE-001.2 (`POST /api/v1/session/commands`) must be implemented before MISSION-BE-004.1-S3 can be verified end-to-end.

1. MISSION-INFRA-004.1: Confirm `DELETE /api/v1/session` requests and the "Session reset" `INFO` log line appear in `docker logs <container>` (Assumption: test with a stubbed delete handler returning HTTP 204; no new configuration beyond MISSION-INFRA-001.4)
2. MISSION-BE-004.1: Implement `DELETE /api/v1/session` on the Mission Service: remove the session from InMemorySessionRepository; return HTTP 204 No Content on success; return 404 on `SessionNotFoundError`
3. MISSION-FE-004.1: Implement the reset button in App with an API Client `DELETE /api/v1/session` call; clear all App state on success; surface `SESSION_NOT_FOUND` error on 404
4. MISSION-STORY-004 end-to-end verification: Player resets an active session via the reset button; Grid View goes blank; `GET /api/v1/session/history` returns 404; player creates a new session on plateau `3 3` and Grid View renders a 4x4 grid (MISSION-STORY-004-S1, MISSION-STORY-004-S3, MISSION-STORY-004-S4)

---

## MISSION-STORY-005: Clear Errors When a Service Fails

**Priority**: Supporting (80%)
**Features**: F-3 (Command execution)
**Gap**: No feature in Chapter 1.1 (F-1 through F-7) names failure handling. This story is derived from the error handling rules of Chapter 8.3, which apply to every request of the other stories.
**Architecture references**:
* Chapter 8.3 (08-cross-cutting-concepts.md): every FastAPI service maps an unhandled exception to HTTP 500 `INTERNAL_ERROR` without a stack trace; the Mission Service HTTP Client raises `ServiceUnavailableError` (connection refused or timeout, HTTP 503) and `DownstreamError(status, body)` (non-2xx, HTTP 502); the Frontend API Client shows "Cannot reach server" on a network error
* Chapter 5.2 (05-building-block-view.md): Mission Service HTTP Client calls Command Service and Simulation Service
* Chapter 11 (11-risks-and-technical-debts.md): R-03 (a crashed uvicorn process blocks commands until supervisord restarts it), D-02 (single attempt, no retries)

AS A Player
I WANT a clear message when a part of the system fails
SO THAT I know the problem is on the server side and my input or session is not the cause

---

### Scenarios

#### SCENARIO 1: Command Service is unreachable

**Scenario ID**: MISSION-STORY-005-S1

**GIVEN**
* An active session exists with plateau `5 5` and Rover 0 at `1 2 N`
* The Command Service does not accept connections

**WHEN**
* The player submits `M` for Rover 0

**THEN**
* Assumption: HTTP 503 is returned with `{ "error": "SERVICE_UNAVAILABLE", "detail": "Command Service is unavailable" }` (Chapter 8.3 gives the status only; the error code and text are assumed)
* Rover 0 stays at `1 2 N` and the step history stays empty
* Assumption: verified in process with the real HTTP adapters pointed at a closed port, because the running container cannot stop one of its own services from the outside

#### SCENARIO 2: Simulation Service is unreachable

**Scenario ID**: MISSION-STORY-005-S2

**GIVEN**
* An active session exists with plateau `5 5` and Rover 0 at `1 2 N`
* The Command Service works and the Simulation Service does not accept connections

**WHEN**
* The player submits `M` for Rover 0

**THEN**
* HTTP 503 is returned with `{ "error": "SERVICE_UNAVAILABLE", "detail": "Simulation Service is unavailable" }`
* Rover 0 stays at `1 2 N` and the step history stays empty

---

### Frontend Stories

#### MISSION-FE-005.1: API Client reports an unreachable server

**Parent**: MISSION-STORY-005
**Component**: API Client (05-building-block-view.md, Chapter 5.2)
**Architecture references**:
* Chapter 8.3 (08-cross-cutting-concepts.md): network errors show a generic "Cannot reach server" message; non-2xx responses surface the `detail` field

AS A Player
I WANT to see "Cannot reach server" when the browser cannot reach the kata
SO THAT I do not mistake a stopped server for a problem with my input

##### SCENARIO 1: Network error shows "Cannot reach server"

**Scenario ID**: MISSION-FE-005.1-S1

**GIVEN**
* The server cannot be reached (`fetch` rejects with a network error)

**WHEN**
* The API Client sends any request, for example `POST /api/v1/session`

**THEN**
* The API Client rejects with the message "Cannot reach server"
* The raw network error text is not shown to the player

##### SCENARIO 2: Service unavailable response shows its detail

**Scenario ID**: MISSION-FE-005.1-S2

**GIVEN**
* `POST /api/v1/session/commands` answers HTTP 503 with `{ "error": "SERVICE_UNAVAILABLE", "detail": "Command Service is unavailable" }`

**WHEN**
* The API Client submits commands

**THEN**
* The API Client rejects with status 503, code `SERVICE_UNAVAILABLE` and the message "Command Service is unavailable"

---

### Backend Stories

#### MISSION-BE-005.1: Mission Service HTTP Client maps downstream failures

**Parent**: MISSION-STORY-005
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 8.3 (08-cross-cutting-concepts.md): connection refused or timeout raises `ServiceUnavailableError` -> HTTP 503; a non-2xx response raises `DownstreamError(status, body)` -> HTTP 502; HTTP 422 `UNKNOWN_COMMAND` from the Command Service is passed through (QS-07, see COMMAND-STORY-002)

AS A Mission Service
I WANT to turn every failed call to the Command Service or the Simulation Service into a typed error
SO THAT the API Router answers with a clear status and body instead of a stack trace

##### SCENARIO 1: Unreachable Command Service returns 503

**Scenario ID**: MISSION-BE-005.1-S1

**GIVEN**
* An active session exists and the Command Service refuses the connection

**WHEN**
* `POST /api/v1/session/commands` is called with `M` for Rover 0

**THEN**
* HTTP 503 is returned with `{ "error": "SERVICE_UNAVAILABLE", "detail": "Command Service is unavailable" }`

##### SCENARIO 2: Command Service error other than 422 returns 502

**Scenario ID**: MISSION-BE-005.1-S2

**GIVEN**
* An active session exists and the Command Service answers HTTP 500

**WHEN**
* `POST /api/v1/session/commands` is called with `M` for Rover 0

**THEN**
* Assumption: HTTP 502 is returned with `{ "error": "BAD_GATEWAY", "detail": "Command Service answered with status 500" }` (Chapter 8.3 gives the status only)

##### SCENARIO 3: Unreachable Simulation Service returns 503

**Scenario ID**: MISSION-BE-005.1-S3

**GIVEN**
* An active session exists, the Command Service works and the Simulation Service refuses the connection

**WHEN**
* `POST /api/v1/session/commands` is called with `M` for Rover 0

**THEN**
* HTTP 503 is returned with `{ "error": "SERVICE_UNAVAILABLE", "detail": "Simulation Service is unavailable" }`

##### SCENARIO 4: Simulation Service error returns 502

**Scenario ID**: MISSION-BE-005.1-S4

**GIVEN**
* An active session exists, the Command Service works and the Simulation Service answers HTTP 500

**WHEN**
* `POST /api/v1/session/commands` is called with `M` for Rover 0

**THEN**
* HTTP 502 is returned with `{ "error": "BAD_GATEWAY", "detail": "Simulation Service answered with status 500" }`

---

#### MISSION-BE-005.2: Every service answers an unexpected error with 500 INTERNAL_ERROR

**Parent**: MISSION-STORY-005
**Service**: Mission Service (`127.0.0.1:8000`), Command Service (`127.0.0.1:8001`), Simulation Service (`127.0.0.1:8002`)
**Architecture references**:
* Chapter 8.3 (08-cross-cutting-concepts.md): each FastAPI service registers a global exception handler; an unhandled exception returns HTTP 500 `INTERNAL_ERROR`; no stack traces are exposed to callers

AS A caller of any service
I WANT an unexpected failure to come back as a short JSON error
SO THAT no stack trace or internal detail leaks out of the service

##### SCENARIO 1: Mission Service hides an unexpected error

**Scenario ID**: MISSION-BE-005.2-S1

**GIVEN**
* An active session exists and the Command Client raises an unexpected exception

**WHEN**
* `POST /api/v1/session/commands` is called

**THEN**
* Assumption: HTTP 500 is returned with `{ "error": "INTERNAL_ERROR", "detail": "Unexpected server error" }` (the detail text is assumed)
* The response contains no exception text or stack trace

##### SCENARIO 2: Command Service hides an unexpected error

**Scenario ID**: MISSION-BE-005.2-S2

**GIVEN**
* The command parser raises an unexpected exception

**WHEN**
* `POST /api/v1/commands/parse` is called with `M`

**THEN**
* HTTP 500 is returned with `{ "error": "INTERNAL_ERROR", "detail": "Unexpected server error" }`

##### SCENARIO 3: Simulation Service hides an unexpected error

**Scenario ID**: MISSION-BE-005.2-S3

**GIVEN**
* The simulation rules raise an unexpected exception

**WHEN**
* `POST /api/v1/simulation/move` is called with a valid move request

**THEN**
* HTTP 500 is returned with `{ "error": "INTERNAL_ERROR", "detail": "Unexpected server error" }`

---

### Infrastructure Stories

No infrastructure change: the error mapping lives in the service code, and the existing logging (MISSION-INFRA-001.4) already forwards the uvicorn access lines with the 5xx statuses to `docker logs`.

---

### Implementation Order

1. MISSION-BE-005.1: `ServiceUnavailableError` and `DownstreamError` in the Mission Service HTTP Clients, mapped to HTTP 503 and HTTP 502
2. MISSION-BE-005.2: global HTTP 500 `INTERNAL_ERROR` handler in the Mission, Command and Simulation Services
3. MISSION-FE-005.1: "Cannot reach server" in the API Client on a network error
4. MISSION-STORY-005 end-to-end verification: an unreachable Command Service or Simulation Service returns HTTP 503 and leaves the session unchanged (MISSION-STORY-005-S1, MISSION-STORY-005-S2)
