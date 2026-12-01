# Simulation User Stories

## SIMULATION-STORY-001: Rover Turns and Moves, Final Position Reported

**Priority**: Core (20%)
**Features**: F-3 (Command execution), F-5 (State reporting), F-6 (Visual grid)
**Architecture references**:
* Chapter 6.2 (06-runtime-view.md): Execute Commands, Happy Path, full walkthrough steps 1-8
* Chapter 5.1 (05-building-block-view.md): Simulation Service responsibility; `POST /api/v1/simulation/move` endpoint (internal, called by Mission Service); stateless
* Chapter 5.2 (05-building-block-view.md): Simulation Service components (API Router, Simulation domain); Mission Service components (Mission Service app, HTTP Client, InMemorySessionRepository); Frontend components (App, Grid View, API Client); `Step` value object; `Rover`, `Plateau`, `Operation`, `Heading`, `Position` domain types
* Chapter 1.1 (01-introduction-and-goals.md): Kata example, Rover 1 at `1 2 N` + `LMLMLMLMM` = `1 3 N`; Rover 2 at `3 3 E` + `MMRMMRMRRM` = `5 1 E`
* Chapter 8.3 (08-cross-cutting-concepts.md): `SessionNotFoundError` -> HTTP 404

AS A Player
I WANT to submit a command string for a rover and see its updated position and heading on the grid after each command is applied
SO THAT I can confirm the rover moved correctly and use the result as the starting point for further commands

---

### Scenarios

#### SCENARIO 1: Kata example - Rover 0 completes LMLMLMLMM from 1 2 N

**Scenario ID**: SIMULATION-STORY-001-S1

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `1 2 N`, Rover 1 at `3 3 E`
* The player has entered command string `LMLMLMLMM` for Rover 0

**WHEN**
* The player submits the Command Form for Rover 0 with command string `LMLMLMLMM`

**THEN**
* Assumption: The Mission Service responds HTTP 200 with Rover 0 at `1 3 N` and 9 new `Step` records (Chapter 6.2 step 7 confirms updated states and new steps are returned; response field names and status code are not specified by the architecture)
* The Grid View renders Rover 0 at cell `(1,3)` facing `N` (kata specification, Chapter 1.1)

---

#### SCENARIO 2: Kata example - Rover 1 completes MMRMMRMRRM from 3 3 E

**Scenario ID**: SIMULATION-STORY-001-S2

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `1 2 N`, Rover 1 at `3 3 E`
* The player has entered command string `MMRMMRMRRM` for Rover 1

**WHEN**
* The player submits the Command Form for Rover 1 with command string `MMRMMRMRRM`

**THEN**
* Assumption: The Mission Service responds HTTP 200 with Rover 1 at `5 1 E` and 10 new `Step` records
* The Grid View renders Rover 1 at cell `(5,1)` facing `E` (kata specification, Chapter 1.1)

---

#### SCENARIO 3: Single MOVE_FORWARD increments y-coordinate when heading is N

**Scenario ID**: SIMULATION-STORY-001-S3

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `2 2 N`

**WHEN**
* The player submits the Command Form for Rover 0 with command string `M`

**THEN**
* Assumption: The Mission Service responds HTTP 200 with Rover 0 at `2 3 N` and 1 new `Step` with `rejection: null`
* The Grid View renders Rover 0 at cell `(2,3)` facing `N`

---

#### SCENARIO 4: TURN_LEFT rotates heading counter-clockwise

**Scenario ID**: SIMULATION-STORY-001-S4

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `2 2 N`

**WHEN**
* The player submits the Command Form for Rover 0 with command string `L`

**THEN**
* Assumption: The Mission Service responds HTTP 200 with Rover 0 at `2 2 W` and 1 new `Step` with `rejection: null`
* The Grid View renders Rover 0 at cell `(2,2)` facing `W`

---

#### SCENARIO 5: TURN_RIGHT rotates heading clockwise

**Scenario ID**: SIMULATION-STORY-001-S5

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `2 2 N`

**WHEN**
* The player submits the Command Form for Rover 0 with command string `R`

**THEN**
* Assumption: The Mission Service responds HTTP 200 with Rover 0 at `2 2 E` and 1 new `Step` with `rejection: null`
* The Grid View renders Rover 0 at cell `(2,2)` facing `E`

---

#### SCENARIO 6: Official kata sample - two rovers on plateau 5 5 (QS-01)

**Scenario ID**: SIMULATION-STORY-001-S6

**GIVEN**
* No active session exists
* The player creates a session with plateau `5 5` (valid x: 0-5, valid y: 0-5; 36 cells, Chapter 12 Glossary), Rover 0 at `1 2 N`, Rover 1 at `3 3 E`

**WHEN**
* The player submits command string `LMLMLMLMM` for Rover 0
* The player then submits command string `MMRMMRMRRM` for Rover 1

**THEN**
* Rover 0 final position and heading: `1 3 N` (kata specification, Chapter 1.1 and QS-01 in Chapter 10.2)
* Rover 1 final position and heading: `5 1 E` (kata specification, Chapter 1.1 and QS-01 in Chapter 10.2)
* Assumption: HTTP 200 is returned for each command submission with the updated rover states
* The Grid View renders Rover 0 at cell `(1,3)` facing `N` and Rover 1 at cell `(5,1)` facing `E`
* All 9 steps for Rover 0 and all 10 steps for Rover 1 have `rejection: null`

---

### Frontend Stories

#### SIMULATION-FE-001.1: Grid View re-renders with updated rover positions after command submission

**Parent**: SIMULATION-STORY-001
**Component**: Grid View, App (05-building-block-view.md, Chapter 5.2)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): Grid View is purely presentational; App manages rover states and passes them as props; `App -> Grid View` renders with current rover states; API Client receives updated states from `POST /api/v1/session/commands`
* Chapter 6.2 (06-runtime-view.md): Execute Commands, Happy Path, step 8 (Frontend appends new steps to local history and re-renders the grid)

AS A Player
I WANT the grid to update and show the rover at its new position and heading after I submit a command string
SO THAT I can see where the rover ended up without any additional action

##### SCENARIO 1: Grid View shows Rover 0 at final position after kata example commands

**Scenario ID**: SIMULATION-FE-001.1-S1

**GIVEN**
* App state contains plateau `5 5`, Rover 0 at `1 2 N`, Rover 1 at `3 3 E`
* Assumption: The API Client returns a successful response with Rover 0 updated to `1 3 N` and 9 new `Step` records after `POST /api/v1/session/commands`

**WHEN**
* App updates its rover state from the API response and passes the new state to Grid View

**THEN**
* Grid View renders Rover 0 at cell `(1,3)` facing `N`
* Rover 1 icon remains at `(3,3)` facing `E` (unchanged, only Rover 0 was commanded)
* No error message is displayed

##### SCENARIO 2: Grid View shows updated heading after a turn command

**Scenario ID**: SIMULATION-FE-001.1-S2

**GIVEN**
* App state contains plateau `5 5`, Rover 0 at `2 2 N`
* Assumption: The API Client returns a successful response with Rover 0 updated to `2 2 W` after command `L`

**WHEN**
* App updates its rover state and passes it to Grid View

**THEN**
* Grid View renders Rover 0 at cell `(2,2)` facing `W`

---

### Backend Stories

#### SIMULATION-BE-001.1: Simulation Service applies a single Operation to a Rover

**Parent**: SIMULATION-STORY-001
**Service**: Simulation Service (`127.0.0.1:8002`)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): Simulation Service components (API Router, Simulation domain); `POST /api/v1/simulation/move`; inputs are `Rover`, `Operation`, `Plateau`, `frozenset[Position]` of occupied positions excluding the moving rover; returns new immutable `Rover` or `CommandRejection`
* Chapter 5, Key Domain Types (05-building-block-view.md): `Rover`, `Plateau`, `Position`, `Heading`, `Operation` value objects and enums
* Chapter 6.2 (06-runtime-view.md): Execute Commands, Happy Path, steps 5-6 (Mission Service calls `POST /api/v1/simulation/move` per operation; Simulation Service returns new `Rover` state with `rejection: null`)
* Chapter 8.2 (08-cross-cutting-concepts.md): Schema validation at the API Router

AS A Developer
I WANT the Simulation Service `POST /api/v1/simulation/move` endpoint to apply one `Operation` to a `Rover` on a `Plateau` with a given set of occupied positions and return the new immutable `Rover` state
SO THAT the Mission Service can call it once per operation in a loop and collect the resulting states for recording and reporting

##### SCENARIO 1: MOVE_FORWARD from 1 2 N moves rover to 1 3 N

**Scenario ID**: SIMULATION-BE-001.1-S1

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 1, "y": 2, "heading": "N" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }` (field names are not specified by the architecture; `Operation` values `MOVE_FORWARD`, `TURN_LEFT`, `TURN_RIGHT` are defined in Chapter 5, Key Domain Types (05-building-block-view.md))

**WHEN**
* `POST /api/v1/simulation/move` is called on the Simulation Service

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 1, "y": 3, "heading": "N" }, "rejection": null }` (field names and envelope are not specified by the architecture)

##### SCENARIO 2: TURN_LEFT from N rotates rover to face W, position unchanged

**Scenario ID**: SIMULATION-BE-001.1-S2

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 2, "y": 2, "heading": "N" }, "operation": "TURN_LEFT", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }`

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 2, "y": 2, "heading": "W" }, "rejection": null }`

##### SCENARIO 3: TURN_RIGHT from N rotates rover to face E, position unchanged

**Scenario ID**: SIMULATION-BE-001.1-S3

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 2, "y": 2, "heading": "N" }, "operation": "TURN_RIGHT", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }`

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 2, "y": 2, "heading": "E" }, "rejection": null }`

##### SCENARIO 4: Full heading cycle - four TURN_LEFT calls return rover to original heading

**Scenario ID**: SIMULATION-BE-001.1-S4

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 0, "y": 0, "heading": "N" }, "operation": "TURN_LEFT", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }` called four times in sequence, each time using the heading returned by the previous call

**WHEN**
* `POST /api/v1/simulation/move` is called four times

**THEN**
* After 4 calls the rover heading is `N` again: N -> W -> S -> E -> N
* Position `(0,0)` is unchanged throughout

##### SCENARIO 5: MOVE_FORWARD heading N increments y by 1

**Scenario ID**: SIMULATION-BE-001.1-S5

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 2, "y": 2, "heading": "N" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }`

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 2, "y": 3, "heading": "N" }, "rejection": null }`

##### SCENARIO 6: MOVE_FORWARD heading E increments x by 1

**Scenario ID**: SIMULATION-BE-001.1-S6

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 2, "y": 2, "heading": "E" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }`

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 3, "y": 2, "heading": "E" }, "rejection": null }`

##### SCENARIO 7: MOVE_FORWARD heading S decrements y by 1

**Scenario ID**: SIMULATION-BE-001.1-S7

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 2, "y": 2, "heading": "S" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }`

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 2, "y": 1, "heading": "S" }, "rejection": null }`

##### SCENARIO 8: MOVE_FORWARD heading W decrements x by 1

**Scenario ID**: SIMULATION-BE-001.1-S8

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 2, "y": 2, "heading": "W" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }`

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 1, "y": 2, "heading": "W" }, "rejection": null }`

---

#### SIMULATION-BE-001.2: Mission Service simulation loop records Steps and returns updated rover states

**Parent**: SIMULATION-STORY-001
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): Mission Service (app) orchestration; HTTP Client calls `POST /api/v1/simulation/move` per operation; `InMemorySessionRepository` `save()`; `Session.rovers` and `Session.history` updated after each step
* Chapter 5, Key Domain Types (05-building-block-view.md): `Step` value object fields: `rover_index`, `operation`, `resulting_position`, `resulting_heading`, `rejection`
* Chapter 5, Step History Contract (05-building-block-view.md): each `Step` carries full resulting state; `rejection: null` for successful moves
* Chapter 6.2 (06-runtime-view.md): Execute Commands, Happy Path, steps 5-8 (simulation loop, step recording, session save, response with updated rover states and new steps)

**Depends on**: COMMAND-BE-001.2 (parse phase: session load and Command Service call)

AS A Developer
I WANT the Mission Service to iterate over the `Operation` list from the parse phase, call `POST /api/v1/simulation/move` once per operation, record each result as a `Step` in the session history, save the updated session, and return all updated rover states plus the new steps
SO THAT the full command execution cycle is complete and the step history is a correct, ordered record of every move

##### SCENARIO 1: Simulation loop for kata example produces correct final state and 9 steps

**Scenario ID**: SIMULATION-BE-001.2-S1

**GIVEN**
* An active session in InMemorySessionRepository with plateau `5 5`, Rover 0 at `1 2 N`, Rover 1 at `3 3 E`
* The parse phase (COMMAND-BE-001.2) has returned the 9-operation list for `LMLMLMLMM`

**WHEN**
* The Mission Service executes the simulation loop: for each of the 9 operations, it collects occupied positions of all rovers except Rover 0 and calls `POST /api/v1/simulation/move`

**THEN**
* `POST /api/v1/simulation/move` is called exactly 9 times
* After the loop, Rover 0 state in the session is `1 3 N`
* The session history has 9 new `Step` records, each with `rover_index: 0`, the corresponding `operation`, `resulting_position`, `resulting_heading`, and `rejection: null`
* Assumption: HTTP 200 is returned with updated rover states (Rover 0 at `1 3 N`, Rover 1 unchanged at `3 3 E`) and the 9 new steps (response field names and status code are not specified by the architecture)
* InMemorySessionRepository holds the updated session with Rover 0 at `1 3 N` and 9 appended steps

##### SCENARIO 2: Occupied positions exclude the moving rover on each call

**Scenario ID**: SIMULATION-BE-001.2-S2

**GIVEN**
* An active session with plateau `5 5`, Rover 0 at `1 2 N`, Rover 1 at `3 3 E`
* The parse phase has returned `[MOVE_FORWARD]` for Rover 0

**WHEN**
* The Mission Service calls `POST /api/v1/simulation/move` for Rover 0

**THEN**
* The `occupied_positions` passed to the Simulation Service contains the position of Rover 1 (`3 3`) but not the current position of Rover 0 (`1 2`), as defined in Chapter 5.2, Simulation Service components (the moving rover is excluded)

##### SCENARIO 3: Each step in history carries the full resulting state

**Scenario ID**: SIMULATION-BE-001.2-S3

**GIVEN**
* The simulation loop for `LMLMLMLMM` on Rover 0 starting at `1 2 N` has completed

**WHEN**
* The session history is inspected

**THEN**
* Every `Step` record contains non-null values for `rover_index`, `operation`, `resulting_position`, and `resulting_heading`
* Every `Step` has `rejection: null` (no rejections occur in the kata example happy path)
* The final `Step` shows `resulting_position: { x: 1, y: 3 }` and `resulting_heading: "N"`

---

### Infrastructure Stories

The Simulation Service container, its statelessness, the absence of an event bus, and logging observability follow the same patterns established in COMMAND-INFRA-001.1 through COMMAND-INFRA-001.4. Test execution in Docker is defined once in MISSION-INFRA-001.5 and applies to this service without a new sub-story. Full INFRA definitions for the Simulation Service are provided below; they reference the patterns from MISSION-INFRA-001 and COMMAND-INFRA-001 where applicable.

#### SIMULATION-INFRA-001.1: Deploy the Simulation Service inside the single container

**Parent**: SIMULATION-STORY-001
**Service**: Simulation Service (uvicorn on `127.0.0.1:8002`)
**Architecture references**:
* Chapter 7.1 (07-deployment-view.md): Single Docker image; supervisord starts uvicorn (Simulation Service) on `127.0.0.1:8002`; nginx proxies `/api/v1/simulation*` to `http://127.0.0.1:8002`; `docker build -t mars-rover .` and `docker run -p 8080:8080 mars-rover`
* Chapter 7.3 (07-deployment-view.md): Source `src/simulation/`, tests `tests/simulation/`; root multi-stage Dockerfile; `runtime` stage is the default build target
* Chapter 8.5 (08-cross-cutting-concepts.md): `LOG_LEVEL` default `INFO`; `UVICORN_HOST` default `127.0.0.1`; `UVICORN_PORT` default `8002` for Simulation Service
* ADR-011 (09-architecture-decisions.md): Single-container deployment; supervisord as PID 1; Docker Compose removed; loopback binding keeps uvicorn unreachable from outside the container

AS A Developer
I WANT the Simulation Service to run as a uvicorn process supervised by supervisord inside the single Docker container, bound to `127.0.0.1:8002`
SO THAT the Mission Service can call `POST /api/v1/simulation/move` on it via the loopback and no port is exposed directly to the host

##### SCENARIO 1: Simulation Service starts and is reachable from the Mission Service

**Scenario ID**: SIMULATION-INFRA-001.1-S1

**GIVEN**
* The root `Dockerfile` `runtime` stage is used (default target)
* Assumption: `supervisord.conf` starts uvicorn for the Simulation Service on `127.0.0.1:8002` with `LOG_LEVEL=INFO`, `UVICORN_HOST=127.0.0.1`, `UVICORN_PORT=8002` (Chapter 8.5 defaults)
* The container is started: `docker build -t mars-rover .` then `docker run -p 8080:8080 mars-rover`
* Assumption: Probe body `{ "rover": { "x": 1, "y": 2, "heading": "N" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }` (request field names are not specified by the architecture)

**WHEN**
* The Mission Service calls `POST http://127.0.0.1:8002/api/v1/simulation/move` with the probe body from inside the container

**THEN**
* HTTP 200 is returned, confirming the Simulation Service uvicorn process is running and reachable on the loopback from within the same container

##### SCENARIO 2: Simulation Service port is not reachable from the host

**Scenario ID**: SIMULATION-INFRA-001.1-S2

**GIVEN**
* The container is running with only port 8080 published (`-p 8080:8080`)

**WHEN**
* A TCP connection is attempted to `localhost:8002` from the host machine

**THEN**
* The connection is refused, confirming the uvicorn process is bound to `127.0.0.1` inside the container and is not reachable externally (Chapter 7.1)

---

#### SIMULATION-INFRA-001.2: Simulation Service is stateless (no data store)

**Parent**: SIMULATION-STORY-001
**Service**: Simulation Service (`127.0.0.1:8002`)
**Architecture references**:
* Chapter 5.1 (05-building-block-view.md): Simulation Service, "None (stateless)" under Data owned
* Chapter 5.2 (05-building-block-view.md): Simulation Service components contain no repository or storage component
* ADR-005 (09-architecture-decisions.md): In-process memory as the only state store; Command Service and Simulation Service are stateless

Not applicable for a persistent data store. The Simulation Service owns no state: it receives a move request, computes the result, and returns it. No repository, dict, or file is written. Same pattern as COMMAND-INFRA-001.2.

AS A Developer
I WANT to confirm that the Simulation Service holds no state between requests
SO THAT it can be restarted without data-loss concerns and its statelessness is verifiable by test

##### SCENARIO 1: Simulation Service retains no state between requests

**Scenario ID**: SIMULATION-INFRA-001.2-S1

**GIVEN**
* The container is running (`docker run -p 8080:8080 mars-rover`)
* Assumption: The Mission Service has called `POST http://127.0.0.1:8002/api/v1/simulation/move` with rover at `1 2 N`, operation `MOVE_FORWARD`, and received rover at `1 3 N`

**WHEN**
* The container is stopped and restarted: `docker run -p 8080:8080 mars-rover`
* Assumption: `POST http://127.0.0.1:8002/api/v1/simulation/move` is called again with rover at `2 2 N`, operation `TURN_LEFT`

**THEN**
* HTTP 200 is returned with rover at `2 2 W`, confirming the Simulation Service has no memory of the previous request and behaves identically after restart

---

#### SIMULATION-INFRA-001.3: No event bus (synchronous REST only)

**Parent**: SIMULATION-STORY-001
**Service**: Simulation Service (`127.0.0.1:8002`)
**Architecture references**:
* ADR-009 (09-architecture-decisions.md): Synchronous REST for inter-service communication; no message broker
* ADR-011 (09-architecture-decisions.md): Single container; no Docker Compose; no broker process

Not applicable. ADR-009 explicitly rejects a message broker. See MISSION-INFRA-001.3 for the full rationale.

---

#### SIMULATION-INFRA-001.4: Logging observability for the Simulation Service

**Parent**: SIMULATION-STORY-001
**Service**: Simulation Service (`127.0.0.1:8002`)
**Architecture references**:
* Chapter 8.4 (08-cross-cutting-concepts.md): All FastAPI services log incoming request method and path, response status, and latency via uvicorn access log to stdout; supervisord forwards all process output to stdout; observable via `docker logs`; `LOG_LEVEL` env var (default `INFO`)
* ADR-011 (09-architecture-decisions.md): supervisord configured to redirect all process output to stdout; logs visible via `docker logs`

AS A Developer
I WANT the Simulation Service to emit uvicorn access log lines to stdout for each request
SO THAT I can observe move requests and their outcomes using `docker logs <container>`

**Note**: Chapter 8.4 defines application-level `INFO` logging only for the Mission Service. The Simulation Service is covered only by the uvicorn access log. Same pattern as COMMAND-INFRA-001.4. No `/health` endpoint is defined (gap noted in MISSION-INFRA-001.4).

##### SCENARIO 1: Move request is logged

**Scenario ID**: SIMULATION-INFRA-001.4-S1

**GIVEN**
* The container is running with `LOG_LEVEL=INFO` (default per Chapter 8.5)

**WHEN**
* Assumption: The Mission Service calls `POST http://127.0.0.1:8002/api/v1/simulation/move` with rover at `1 2 N`, operation `MOVE_FORWARD`, and the Simulation Service returns HTTP 200

**THEN**
* `docker logs <container>` shows a uvicorn access log line containing `POST /api/v1/simulation/move` and status `200`

---

### Implementation Order

1. SIMULATION-INFRA-001.1: Configure the Simulation Service uvicorn process in `supervisord.conf` and the root `Dockerfile` `runtime` stage; verify it is reachable on `127.0.0.1:8002` from within the container
2. SIMULATION-INFRA-001.2: Confirm Simulation Service is stateless (no repository; restart-and-call test)
3. SIMULATION-INFRA-001.3: Confirm no event bus (see MISSION-INFRA-001.3, ADR-009)
4. SIMULATION-INFRA-001.4: Confirm uvicorn access log output via `docker logs <container>`
5. (Shared) MISSION-INFRA-001.5: Test execution in Docker - defined once in MISSION-STORY-001; no new story needed here
6. SIMULATION-BE-001.1: Implement `POST /api/v1/simulation/move` with Simulation domain logic (turn and move rules, all four headings)
7. SIMULATION-BE-001.2: Extend Mission Service `POST /api/v1/session/commands` with the simulation loop (builds on COMMAND-BE-001.2 parse phase: iterate operations, call Simulation Service, record Steps, save session, return updated states)
8. SIMULATION-FE-001.1: Implement Grid View re-render with updated rover positions after command submission
9. SIMULATION-STORY-001 end-to-end verification: Player submits `LMLMLMLMM` for Rover 0 and `MMRMMRMRRM` for Rover 1 on plateau `5 5`; Grid View renders Rover 0 at `1 3 N` and Rover 1 at `5 1 E` (SIMULATION-STORY-001-S6)

---

## SIMULATION-STORY-002: Reject Out-of-Bounds Moves

**Priority**: Supporting (80%)
**Features**: F-4 (Collision detection)
**Architecture references**:
* Chapter 6.4 (06-runtime-view.md): Command Rejected: Out of Bounds, full walkthrough steps 1-5
* Chapter 5, Rejected-Move Behaviour (05-building-block-view.md): when the Simulation Service returns `OUT_OF_BOUNDS`, the Mission Service keeps the rover at its current position and appends a `Step` with `rejection` set
* Chapter 5.2 (05-building-block-view.md): Simulation domain component; `POST /api/v1/simulation/move` inputs and `CommandRejection` return
* Chapter 5, Key Domain Types (05-building-block-view.md): `CommandRejection` value object (`OUT_OF_BOUNDS` or `COLLISION`); `Step` with `rejection` field
* Chapter 5, Step History Contract (05-building-block-view.md): step history records rejected moves; `rejection` field is non-null for refused moves
* Chapter 10.2 (10-quality-requirements.md): QS-03 - Rover stays at `0 0 S` on plateau `5 5` after `M`; `rejection: "OUT_OF_BOUNDS"`; HTTP 200

AS A Player
I WANT a move that would take a rover off the plateau to be rejected and the rover to stay in place
SO THAT I know immediately when a command would go out of bounds and can see the failed attempt in the history

---

### Scenarios

#### SCENARIO 1: MOVE_FORWARD rejected at south edge facing S (QS-03)

**Scenario ID**: SIMULATION-STORY-002-S1

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `0 0 S`

**WHEN**
* The player submits the Command Form for Rover 0 with command string `M`

**THEN**
* Rover 0 remains at `0 0 S` in the response (position and heading unchanged)
* Assumption: HTTP 200 is returned (Chapter 6.4 step 4 confirms HTTP 200; response field names are not specified by the architecture)
* Assumption: The response contains a step with `rejection: "OUT_OF_BOUNDS"` (Chapter 6.4 step 4; `OUT_OF_BOUNDS` value from Chapter 5, Key Domain Types)
* The Grid View renders Rover 0 at `(0,0)` facing `S` with an out-of-bounds indicator on that step (Chapter 6.4 step 5)

---

#### SCENARIO 2: MOVE_FORWARD rejected at north edge facing N

**Scenario ID**: SIMULATION-STORY-002-S2

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `2 5 N`

**WHEN**
* The player submits the Command Form for Rover 0 with command string `M`

**THEN**
* Rover 0 remains at `2 5 N`
* Assumption: HTTP 200 is returned with `rejection: "OUT_OF_BOUNDS"` for that step
* The Grid View renders Rover 0 at `(2,5)` facing `N` with an out-of-bounds indicator

---

#### SCENARIO 3: MOVE_FORWARD rejected at east edge facing E

**Scenario ID**: SIMULATION-STORY-002-S3

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `5 2 E`

**WHEN**
* The player submits the Command Form for Rover 0 with command string `M`

**THEN**
* Rover 0 remains at `5 2 E`
* Assumption: HTTP 200 is returned with `rejection: "OUT_OF_BOUNDS"` for that step
* The Grid View renders Rover 0 at `(5,2)` facing `E` with an out-of-bounds indicator

---

#### SCENARIO 4: Rejected move is recorded in history; subsequent valid move succeeds

**Scenario ID**: SIMULATION-STORY-002-S4

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `0 0 S`

**WHEN**
* The player submits the Command Form for Rover 0 with command string `MR`

**THEN**
* The first operation (`MOVE_FORWARD`) is rejected with `OUT_OF_BOUNDS`; Rover 0 stays at `0 0 S`
* The second operation (`TURN_RIGHT`) succeeds; Rover 0 is now at `0 0 W`
* Assumption: The response contains 2 `Step` records: the first with `rejection: "OUT_OF_BOUNDS"`, the second with `rejection: null`
* The Grid View renders Rover 0 at `(0,0)` facing `W`

---

### Frontend Stories

#### SIMULATION-FE-002.1: Grid View marks out-of-bounds steps with a visual indicator

**Parent**: SIMULATION-STORY-002
**Component**: Grid View, App (05-building-block-view.md, Chapter 5.2)
**Architecture references**:
* Chapter 6.4 (06-runtime-view.md): step 5 - Frontend renders rover in original position and marks step with out-of-bounds indicator
* Chapter 5.2 (05-building-block-view.md): Grid View is purely presentational; App passes rover states and step history as props
* Chapter 5, Step History Contract (05-building-block-view.md): `rejection` field is `"OUT_OF_BOUNDS"` or `null` per step

AS A Player
I WANT the grid to show the rover unmoved and mark the failed step with a visible out-of-bounds indicator
SO THAT I can see at a glance that the move was refused and why

##### SCENARIO 1: Grid View renders rover unmoved with out-of-bounds indicator

**Scenario ID**: SIMULATION-FE-002.1-S1

**GIVEN**
* App state contains plateau `5 5`, Rover 0 at `0 0 S`
* Assumption: The API Client returns a response with Rover 0 still at `0 0 S` and 1 new `Step` with `rejection: "OUT_OF_BOUNDS"`

**WHEN**
* App updates its state from the API response and passes it to Grid View

**THEN**
* Grid View renders Rover 0 at cell `(0,0)` facing `S` (position unchanged)
* The step is marked with an out-of-bounds indicator (Chapter 6.4 step 5; exact visual form is not specified by the architecture)
* No error dialog or blocking message is shown (HTTP 200 is returned, not an error)

---

### Backend Stories

#### SIMULATION-BE-002.1: Simulation Service returns OUT_OF_BOUNDS rejection for a move outside the plateau

**Parent**: SIMULATION-STORY-002
**Service**: Simulation Service (`127.0.0.1:8002`)
**Architecture references**:
* Chapter 6.4 (06-runtime-view.md): steps 2-3 - Simulation Service computes target cell, finds it outside `(0,0)-(width,height)`, returns `{ rover: unchanged, rejection: "OUT_OF_BOUNDS" }`
* Chapter 5.2 (05-building-block-view.md): Simulation domain component; `POST /api/v1/simulation/move`
* Chapter 5, Key Domain Types (05-building-block-view.md): `CommandRejection` value object; `OUT_OF_BOUNDS`
* Chapter 10.2 (10-quality-requirements.md): QS-03

AS A Developer
I WANT the Simulation Service to return `rejection: "OUT_OF_BOUNDS"` with the rover unchanged when a `MOVE_FORWARD` would take the rover outside the plateau boundary
SO THAT the Mission Service can record the rejected step without altering the rover's position

##### SCENARIO 1: MOVE_FORWARD south from (0,0) on plateau 5 5 is rejected (QS-03)

**Scenario ID**: SIMULATION-BE-002.1-S1

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 0, "y": 0, "heading": "S" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }`

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 0, "y": 0, "heading": "S" }, "rejection": "OUT_OF_BOUNDS" }` (rover unchanged; `OUT_OF_BOUNDS` from Chapter 5, Key Domain Types; field names not specified by the architecture)

##### SCENARIO 2: MOVE_FORWARD north from (2,5) on plateau 5 5 is rejected

**Scenario ID**: SIMULATION-BE-002.1-S2

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 2, "y": 5, "heading": "N" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }`

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 2, "y": 5, "heading": "N" }, "rejection": "OUT_OF_BOUNDS" }`

##### SCENARIO 3: MOVE_FORWARD east from (5,2) on plateau 5 5 is rejected

**Scenario ID**: SIMULATION-BE-002.1-S3

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 5, "y": 2, "heading": "E" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }`

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 5, "y": 2, "heading": "E" }, "rejection": "OUT_OF_BOUNDS" }`

##### SCENARIO 4: Turn commands at the boundary are never rejected (only MOVE_FORWARD can go out of bounds)

**Scenario ID**: SIMULATION-BE-002.1-S4

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 0, "y": 0, "heading": "S" }, "operation": "TURN_LEFT", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }`

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 0, "y": 0, "heading": "E" }, "rejection": null }` (turn commands do not change position; no boundary violation possible)

---

#### SIMULATION-BE-002.2: Mission Service records OUT_OF_BOUNDS step and keeps rover position

**Parent**: SIMULATION-STORY-002
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 6.4 (06-runtime-view.md): steps 3-5 - Mission Service keeps rover position, appends `Step` with `rejection: "OUT_OF_BOUNDS"`, saves session, responds HTTP 200
* Chapter 5, Rejected-Move Behaviour (05-building-block-view.md): Mission Service leaves rover at current position and records `Step` with `rejection` set; step history is a complete log of all attempted moves including rejected ones

AS A Developer
I WANT the Mission Service to leave the rover at its current position and append a `Step` with `rejection: "OUT_OF_BOUNDS"` when the Simulation Service returns that rejection
SO THAT the history is a complete record of all attempted moves and the rover state is correct for subsequent commands

##### SCENARIO 1: Rejected move is recorded; rover state unchanged in session

**Scenario ID**: SIMULATION-BE-002.2-S1

**GIVEN**
* An active session in InMemorySessionRepository with plateau `5 5`, Rover 0 at `0 0 S`
* Assumption: Request body `{ "rover_index": 0, "commands": "M" }`

**WHEN**
* `POST /api/v1/session/commands` is called (via gateway)

**THEN**
* The Mission Service calls `POST /api/v1/simulation/move` once and receives `rejection: "OUT_OF_BOUNDS"`
* Rover 0 position in InMemorySessionRepository remains `0 0 S`
* The session history gains 1 new `Step` with `rover_index: 0`, `operation: "MOVE_FORWARD"`, `resulting_position: { x: 0, y: 0 }`, `resulting_heading: "S"`, `rejection: "OUT_OF_BOUNDS"`
* Assumption: HTTP 200 is returned (Chapter 6.4 step 4; status code not formally specified)
* Assumption: The response includes Rover 0 still at `0 0 S` and the 1 new step with `rejection: "OUT_OF_BOUNDS"`

##### SCENARIO 2: Rejected step followed by a valid step - both recorded correctly

**Scenario ID**: SIMULATION-BE-002.2-S2

**GIVEN**
* An active session in InMemorySessionRepository with plateau `5 5`, Rover 0 at `0 0 S`
* Assumption: Request body `{ "rover_index": 0, "commands": "MR" }`

**WHEN**
* `POST /api/v1/session/commands` is called

**THEN**
* The Mission Service calls `POST /api/v1/simulation/move` twice
* First call returns `rejection: "OUT_OF_BOUNDS"`; Rover 0 stays at `0 0 S`
* Second call (`TURN_RIGHT`) returns `rejection: null`; Rover 0 moves to `0 0 W`
* The session history gains 2 `Step` records in order: first with `rejection: "OUT_OF_BOUNDS"`, second with `rejection: null`
* InMemorySessionRepository holds Rover 0 at `0 0 W` with 2 appended steps

---

### Infrastructure Stories

SIMULATION-STORY-002 uses the same Simulation Service and Mission Service processes defined in SIMULATION-INFRA-001.1 and MISSION-INFRA-001.1. The statelessness (SIMULATION-INFRA-001.2), event bus absence (SIMULATION-INFRA-001.3), Simulation Service logging (SIMULATION-INFRA-001.4), and test execution in Docker (MISSION-INFRA-001.5) apply unchanged. The new sub-story below covers the Mission Service application-level logging that Chapter 8.4 defines specifically for that service.

#### SIMULATION-INFRA-002.1: Mission Service logs each step result including rejection reason

**Parent**: SIMULATION-STORY-002
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 8.4 (08-cross-cutting-concepts.md): Mission Service logs "each step result (operation, rover index, rejection if any)" to stdout at `INFO` level using Python `logging`; log level controlled by `LOG_LEVEL` env var; supervisord forwards all process output to stdout; observable via `docker logs`
* ADR-011 (09-architecture-decisions.md): supervisord configured to redirect all process output to stdout; logs visible via `docker logs`

AS A Developer
I WANT the Mission Service to emit an `INFO` log line for each step result, including the operation, the rover index, and the rejection reason when present
SO THAT I can confirm rejected moves are recorded correctly by inspecting `docker logs <container>`

##### SCENARIO 1: Rejected move produces an INFO log line with operation, rover index, and OUT_OF_BOUNDS

**Scenario ID**: SIMULATION-INFRA-002.1-S1

**GIVEN**
* The container is running with `LOG_LEVEL=INFO` (default per Chapter 8.5)
* Assumption: The Mission Service is configured (or its simulation loop is stubbed) to receive `rejection: "OUT_OF_BOUNDS"` from the Simulation Service for Rover 0 with operation `MOVE_FORWARD` (the actual domain logic is added in SIMULATION-BE-002.1 and SIMULATION-BE-002.2; this GIVEN can be verified first by injecting a stubbed Simulation Service response in a FastAPI TestClient integration test)

**WHEN**
* `POST http://localhost:8080/api/v1/session/commands` is called with `{ "rover_index": 0, "commands": "M" }` and the Simulation Service (real or stubbed) returns `rejection: "OUT_OF_BOUNDS"`

**THEN**
* `docker logs <container>` shows an `INFO` log line containing the operation (`MOVE_FORWARD`), the rover index (`0`), and the rejection reason (`OUT_OF_BOUNDS`) (Chapter 8.4)

---

### Implementation Order

1. SIMULATION-INFRA-002.1: Add `INFO` log statement in Mission Service for each step result, including operation, rover index, and rejection if any (Chapter 8.4); verify via `docker logs <container>` with a stubbed Simulation Service response returning `OUT_OF_BOUNDS`
2. SIMULATION-BE-002.1: Extend Simulation domain in Simulation Service to return `OUT_OF_BOUNDS` rejection when target cell is outside the inclusive plateau boundary `(0,0)-(width,height)` (builds on SIMULATION-BE-001.1; no new container work)
3. SIMULATION-BE-002.2: Extend Mission Service simulation loop to handle `OUT_OF_BOUNDS` rejection: keep rover position, record `Step` with `rejection` set (builds on SIMULATION-BE-001.2)
4. SIMULATION-FE-002.1: Extend Grid View and App to render out-of-bounds indicator on rejected steps
5. SIMULATION-STORY-002 end-to-end verification: Player submits `M` for Rover 0 at `0 0 S` on plateau `5 5`; rover stays at `0 0 S`; step shows `rejection: "OUT_OF_BOUNDS"`; Grid View renders indicator; `docker logs <container>` shows the INFO log line (SIMULATION-STORY-002-S1, SIMULATION-INFRA-002.1-S1)

---

## SIMULATION-STORY-003: Reject Collision Moves

**Priority**: Supporting (80%)
**Features**: F-4 (Collision detection)
**Architecture references**:
* Chapter 6.3 (06-runtime-view.md): Command Rejected: Collision, full walkthrough steps 1-6
* Chapter 5, Rejected-Move Behaviour (05-building-block-view.md): when the Simulation Service returns `COLLISION`, the Mission Service keeps the rover at its current position and appends a `Step` with `rejection` set
* Chapter 5.2 (05-building-block-view.md): Simulation domain component; `POST /api/v1/simulation/move`; `frozenset[Position]` of occupied positions of all rovers except the moving one; Mission Service (app) collects occupied positions before each call
* Chapter 5, Key Domain Types (05-building-block-view.md): `CommandRejection` value object (`COLLISION`); `Step` with `rejection` field
* Chapter 5, Step History Contract (05-building-block-view.md): step history records rejected moves; `rejection` field is non-null for refused moves
* Chapter 10.2 (10-quality-requirements.md): QS-02 - Rover 0 at `2 2 N`, Rover 1 at `2 3 N`, command `M` for Rover 0; stays at `2 2 N`; `rejection: "COLLISION"`; HTTP 200

AS A Player
I WANT a move that would place a rover on a cell occupied by another rover to be rejected and the rover to stay in place
SO THAT I know immediately when a command would cause a collision and can see the failed attempt in the history

---

### Scenarios

#### SCENARIO 1: MOVE_FORWARD rejected when target cell is occupied by another rover (QS-02)

**Scenario ID**: SIMULATION-STORY-003-S1

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `2 2 N`, Rover 1 at `2 3 N`

**WHEN**
* The player submits the Command Form for Rover 0 with command string `M`

**THEN**
* Rover 0 remains at `2 2 N` in the response (position and heading unchanged)
* Assumption: HTTP 200 is returned (Chapter 6.3 step 5 confirms HTTP 200; response field names are not specified by the architecture)
* Assumption: The response contains a step with `rejection: "COLLISION"` (Chapter 6.3 step 4; `COLLISION` value from Chapter 5, Key Domain Types)
* The Grid View renders Rover 0 at `(2,2)` facing `N` with a collision indicator on that step (Chapter 6.3 step 6)

---

#### SCENARIO 2: MOVE_FORWARD rejected when two rovers are on adjacent cells horizontally

**Scenario ID**: SIMULATION-STORY-003-S2

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `1 3 E`, Rover 1 at `2 3 N`

**WHEN**
* The player submits the Command Form for Rover 0 with command string `M`

**THEN**
* Rover 0 remains at `1 3 E`
* Assumption: HTTP 200 is returned with `rejection: "COLLISION"` for that step
* The Grid View renders Rover 0 at `(1,3)` facing `E` with a collision indicator

---

#### SCENARIO 3: Rejected collision step is recorded in history; subsequent valid move succeeds

**Scenario ID**: SIMULATION-STORY-003-S3

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `2 2 N`, Rover 1 at `2 3 N`

**WHEN**
* The player submits the Command Form for Rover 0 with command string `ML`

**THEN**
* The first operation (`MOVE_FORWARD`) is rejected with `COLLISION`; Rover 0 stays at `2 2 N`
* The second operation (`TURN_LEFT`) succeeds; Rover 0 is now at `2 2 W`
* Assumption: The response contains 2 `Step` records: the first with `rejection: "COLLISION"`, the second with `rejection: null`
* The Grid View renders Rover 0 at `(2,2)` facing `W`

---

#### SCENARIO 4: Rover 1 is not affected by Rover 0's rejected collision move

**Scenario ID**: SIMULATION-STORY-003-S4

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `2 2 N`, Rover 1 at `2 3 N`

**WHEN**
* The player submits `M` for Rover 0 (rejected) and then `M` for Rover 1 (separate submission)

**THEN**
* After Rover 0's rejected move: Rover 0 remains at `2 2 N`, Rover 1 remains at `2 3 N`
* After Rover 1's move (`MOVE_FORWARD` heading `N`): Rover 1 is at `2 4 N`
* Rover 0 is still at `2 2 N` (unaffected by Rover 1's move)
* Assumption: Both submissions return HTTP 200; Rover 0's step has `rejection: "COLLISION"`, Rover 1's step has `rejection: null`

---

### Frontend Stories

#### SIMULATION-FE-003.1: Grid View marks collision steps with a visual indicator

**Parent**: SIMULATION-STORY-003
**Component**: Grid View, App (05-building-block-view.md, Chapter 5.2)
**Architecture references**:
* Chapter 6.3 (06-runtime-view.md): step 6 - Frontend renders rover in original position and marks step with a collision indicator in the replay controls
* Chapter 5.2 (05-building-block-view.md): Grid View is purely presentational; App passes rover states and step history as props
* Chapter 5, Step History Contract (05-building-block-view.md): `rejection` field is `"COLLISION"` or `null` per step

AS A Player
I WANT the grid to show the rover unmoved and mark the failed step with a visible collision indicator
SO THAT I can see at a glance that the move was refused because another rover occupies the target cell

##### SCENARIO 1: Grid View renders rover unmoved with collision indicator

**Scenario ID**: SIMULATION-FE-003.1-S1

**GIVEN**
* App state contains plateau `5 5`, Rover 0 at `2 2 N`, Rover 1 at `2 3 N`
* Assumption: The API Client returns a response with Rover 0 still at `2 2 N` and 1 new `Step` with `rejection: "COLLISION"` after submitting `M` for Rover 0

**WHEN**
* App updates its state from the API response and passes it to Grid View

**THEN**
* Grid View renders Rover 0 at cell `(2,2)` facing `N` (position unchanged)
* Grid View renders Rover 1 at cell `(2,3)` facing `N` (unaffected)
* The step is marked with a collision indicator (Chapter 6.3 step 6; exact visual form is not specified by the architecture)
* No error dialog or blocking message is shown (HTTP 200 is returned, not an error)

##### SCENARIO 2: Grid View distinguishes collision indicator from out-of-bounds indicator

**Scenario ID**: SIMULATION-FE-003.1-S2

**GIVEN**
* App state contains a step history with one step having `rejection: "COLLISION"` and another having `rejection: "OUT_OF_BOUNDS"`

**WHEN**
* Grid View renders the replay at each of those steps

**THEN**
* The collision step is marked with a collision indicator (Chapter 6.3 step 6)
* The out-of-bounds step is marked with an out-of-bounds indicator (Chapter 6.4 step 5)
* The two indicators are visually distinguishable (Assumption: the architecture states only that indicators exist and are shown; the exact visual distinction is not specified - flagged as a gap: Chapter 5 or a UI specification should define the indicator styles)

---

### Backend Stories

#### SIMULATION-BE-003.1: Simulation Service returns COLLISION rejection when target cell is occupied

**Parent**: SIMULATION-STORY-003
**Service**: Simulation Service (`127.0.0.1:8002`)
**Architecture references**:
* Chapter 6.3 (06-runtime-view.md): steps 2-3 - Simulation Service detects that the target cell is in `occupied_positions` and returns `{ rover: unchanged, rejection: "COLLISION" }`
* Chapter 5.2 (05-building-block-view.md): Simulation domain component; `POST /api/v1/simulation/move`; inputs include `frozenset[Position]` of occupied positions of all rovers except the moving one
* Chapter 5, Key Domain Types (05-building-block-view.md): `CommandRejection` value object; `COLLISION`
* Chapter 10.2 (10-quality-requirements.md): QS-02

AS A Developer
I WANT the Simulation Service to return `rejection: "COLLISION"` with the rover unchanged when a `MOVE_FORWARD` would take the rover to a cell listed in `occupied_positions`
SO THAT the Mission Service can record the rejected step without altering the rover's position

##### SCENARIO 1: MOVE_FORWARD north from (2,2) is rejected when (2,3) is occupied (QS-02)

**Scenario ID**: SIMULATION-BE-003.1-S1

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 2, "y": 2, "heading": "N" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [{ "x": 2, "y": 3 }] }` (the occupied position of Rover 1; field names not specified by the architecture)

**WHEN**
* `POST /api/v1/simulation/move` is called on the Simulation Service

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 2, "y": 2, "heading": "N" }, "rejection": "COLLISION" }` (rover unchanged; `COLLISION` from Chapter 5, Key Domain Types; field names not specified by the architecture)

##### SCENARIO 2: MOVE_FORWARD east is rejected when the east cell is occupied

**Scenario ID**: SIMULATION-BE-003.1-S2

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 1, "y": 3, "heading": "E" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [{ "x": 2, "y": 3 }] }`

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 1, "y": 3, "heading": "E" }, "rejection": "COLLISION" }` (rover unchanged)

##### SCENARIO 3: MOVE_FORWARD is accepted when the target cell is not in occupied_positions

**Scenario ID**: SIMULATION-BE-003.1-S3

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 2, "y": 2, "heading": "N" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [{ "x": 3, "y": 3 }] }` (a different cell is occupied)

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 2, "y": 3, "heading": "N" }, "rejection": null }` (the occupied cell is not the target; move succeeds)

##### SCENARIO 4: Turn commands are never rejected for collision (only MOVE_FORWARD can collide)

**Scenario ID**: SIMULATION-BE-003.1-S4

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 2, "y": 2, "heading": "N" }, "operation": "TURN_LEFT", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [{ "x": 2, "y": 3 }] }` (the north cell is occupied, but we are turning)

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 2, "y": 2, "heading": "W" }, "rejection": null }` (turn commands do not change position; no collision possible)

##### SCENARIO 5: Empty occupied_positions never triggers a collision

**Scenario ID**: SIMULATION-BE-003.1-S5

**GIVEN**
* Assumption: Request body `{ "rover": { "x": 2, "y": 2, "heading": "N" }, "operation": "MOVE_FORWARD", "plateau": { "width": 5, "height": 5 }, "occupied_positions": [] }`

**WHEN**
* `POST /api/v1/simulation/move` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "rover": { "x": 2, "y": 3, "heading": "N" }, "rejection": null }` (no occupied positions to collide with)

---

#### SIMULATION-BE-003.2: Mission Service records COLLISION step and keeps rover position

**Parent**: SIMULATION-STORY-003
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 6.3 (06-runtime-view.md): steps 3-5 - Mission Service does not update rover position; appends `Step` with `rejection: "COLLISION"`; saves session; responds HTTP 200
* Chapter 5, Rejected-Move Behaviour (05-building-block-view.md): Mission Service leaves rover at current position and records `Step` with `rejection` set; step history is a complete log of all attempted moves including rejected ones
* Chapter 5.2 (05-building-block-view.md): Mission Service (app) collects occupied positions of all rovers except the moving rover before each `POST /api/v1/simulation/move` call

AS A Developer
I WANT the Mission Service to leave the rover at its current position and append a `Step` with `rejection: "COLLISION"` when the Simulation Service returns that rejection
SO THAT the history is a complete record of all attempted moves and the rover state is correct for subsequent commands

##### SCENARIO 1: Rejected collision move is recorded; rover state unchanged in session (QS-02)

**Scenario ID**: SIMULATION-BE-003.2-S1

**GIVEN**
* An active session in InMemorySessionRepository with plateau `5 5`, Rover 0 at `2 2 N`, Rover 1 at `2 3 N`
* Assumption: Request body `{ "rover_index": 0, "commands": "M" }`

**WHEN**
* `POST http://localhost:8080/api/v1/session/commands` is called (via gateway)

**THEN**
* The Mission Service collects `occupied_positions` = `[{ x: 2, y: 3 }]` (Rover 1's position) before calling the Simulation Service for Rover 0 (Chapter 5.2)
* The Simulation Service returns `rejection: "COLLISION"`
* Rover 0 position in InMemorySessionRepository remains `2 2 N`
* The session history gains 1 new `Step` with `rover_index: 0`, `operation: "MOVE_FORWARD"`, `resulting_position: { x: 2, y: 2 }`, `resulting_heading: "N"`, `rejection: "COLLISION"`
* Assumption: HTTP 200 is returned (Chapter 6.3 step 5)
* Assumption: The response includes Rover 0 still at `2 2 N` and the 1 new step with `rejection: "COLLISION"`

##### SCENARIO 2: Rejected collision step followed by a valid step - both recorded correctly

**Scenario ID**: SIMULATION-BE-003.2-S2

**GIVEN**
* An active session in InMemorySessionRepository with plateau `5 5`, Rover 0 at `2 2 N`, Rover 1 at `2 3 N`
* Assumption: Request body `{ "rover_index": 0, "commands": "ML" }`

**WHEN**
* `POST http://localhost:8080/api/v1/session/commands` is called

**THEN**
* The Mission Service calls `POST /api/v1/simulation/move` twice
* First call (`MOVE_FORWARD`) returns `rejection: "COLLISION"`; Rover 0 stays at `2 2 N`
* Second call (`TURN_LEFT`) returns `rejection: null`; Rover 0 becomes `2 2 W`
* The session history gains 2 `Step` records in order: first with `rejection: "COLLISION"`, second with `rejection: null`
* InMemorySessionRepository holds Rover 0 at `2 2 W` and Rover 1 unchanged at `2 3 N` with 2 appended steps

---

### Infrastructure Stories

SIMULATION-STORY-003 uses the same Simulation Service and Mission Service processes defined in SIMULATION-INFRA-001.1 and MISSION-INFRA-001.1. The statelessness (SIMULATION-INFRA-001.2), event bus absence (SIMULATION-INFRA-001.3), Simulation Service logging (SIMULATION-INFRA-001.4), and test execution in Docker (MISSION-INFRA-001.5) all apply unchanged and are not repeated here.

The Mission Service step-result logging sub-story SIMULATION-INFRA-002.1 already specifies that the `INFO` log line must include the rejection reason when present. That covers `COLLISION` as well as `OUT_OF_BOUNDS` - no new INFRA sub-story is required. The new sub-story below adds only the observable verification for the `COLLISION` case.

#### SIMULATION-INFRA-003.1: Mission Service logs COLLISION rejection in the step-result INFO line

**Parent**: SIMULATION-STORY-003
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 8.4 (08-cross-cutting-concepts.md): Mission Service logs "each step result (operation, rover index, rejection if any)" at `INFO` level; supervisord forwards all process output to stdout; observable via `docker logs`
* SIMULATION-INFRA-002.1: establishes the step-result `INFO` log statement in the Mission Service; this sub-story adds only the `COLLISION` observable

AS A Developer
I WANT to confirm that a `COLLISION` rejection appears in the Mission Service step-result `INFO` log line
SO THAT I can distinguish collision events from out-of-bounds events in `docker logs <container>` without additional tooling

##### SCENARIO 1: COLLISION rejection produces an INFO log line with operation, rover index, and COLLISION

**Scenario ID**: SIMULATION-INFRA-003.1-S1

**GIVEN**
* The container is running with `LOG_LEVEL=INFO` (default per Chapter 8.5)
* Assumption: The Mission Service is configured (or its simulation loop is stubbed) to receive `rejection: "COLLISION"` from the Simulation Service for Rover 0 with operation `MOVE_FORWARD` (the actual domain logic is added in SIMULATION-BE-003.1 and SIMULATION-BE-003.2; this GIVEN can be verified first by injecting a stubbed Simulation Service response in a FastAPI TestClient integration test)

**WHEN**
* `POST http://localhost:8080/api/v1/session/commands` is called with `{ "rover_index": 0, "commands": "M" }` and the Simulation Service (real or stubbed) returns `rejection: "COLLISION"`

**THEN**
* `docker logs <container>` shows an `INFO` log line containing the operation (`MOVE_FORWARD`), the rover index (`0`), and the rejection reason (`COLLISION`) (Chapter 8.4)

---

### Implementation Order

1. SIMULATION-INFRA-003.1: Verify `COLLISION` rejection appears in the Mission Service step-result `INFO` log line via `docker logs <container>` with a stubbed Simulation Service response returning `COLLISION` (extends SIMULATION-INFRA-002.1; no new configuration)
2. SIMULATION-BE-003.1: Extend Simulation domain in Simulation Service to return `COLLISION` rejection when the target cell is in `occupied_positions` (builds on SIMULATION-BE-001.1 and SIMULATION-BE-002.1; no new container work)
3. SIMULATION-BE-003.2: Extend Mission Service simulation loop to handle `COLLISION` rejection: keep rover position, record `Step` with `rejection: "COLLISION"` (builds on SIMULATION-BE-002.2)
4. SIMULATION-FE-003.1: Extend Grid View and App to render collision indicator on rejected steps, visually distinct from the out-of-bounds indicator (builds on SIMULATION-FE-002.1)
5. SIMULATION-STORY-003 end-to-end verification: Player submits `M` for Rover 0 at `2 2 N` with Rover 1 at `2 3 N` on plateau `5 5`; Rover 0 stays at `2 2 N`; step shows `rejection: "COLLISION"`; Grid View renders collision indicator; `docker logs <container>` shows the INFO log line (SIMULATION-STORY-003-S1, SIMULATION-INFRA-003.1-S1)
