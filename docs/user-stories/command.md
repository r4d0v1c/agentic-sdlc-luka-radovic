# Command User Stories

## COMMAND-STORY-001: Submit a Command String

**Priority**: Supporting (80%)
**Features**: F-3 (Command execution)
**Architecture references**:
* Chapter 6.2 (06-runtime-view.md): Execute Commands, Happy Path, steps 1-4
* Chapter 5.1 (05-building-block-view.md): Command Service responsibility; `POST /api/v1/commands/parse` endpoint (internal, called by Mission Service); stateless
* Chapter 5.2 (05-building-block-view.md): Command Service components (API Router, Command Parser); Command Form and API Client frontend components; `Command Form -> API Client -> POST /api/v1/session/commands`
* Chapter 8.2 (08-cross-cutting-concepts.md): Schema validation at the API Router; domain validation in Command Parser
* Chapter 8.3 (08-cross-cutting-concepts.md): `UnknownCommandError` -> HTTP 422, error code `UNKNOWN_COMMAND`

AS A Player
I WANT to type a command string of `L`, `R`, and `M` characters for a rover and submit it
SO THAT each valid command is accepted and parsed without error

---

### Scenarios

#### SCENARIO 1: Submit a valid multi-character command string for one rover

**Scenario ID**: COMMAND-STORY-001-S1

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `1 2 N`, Rover 1 at `3 3 E`
* The player types command string `LMLMLMLMM` for Rover 0

**WHEN**
* The player submits the Command Form

**THEN**
* Assumption: The Frontend sends `POST /api/v1/session/commands` with body `{ "rover_index": 0, "commands": "LMLMLMLMM" }` (Chapter 6.2 step 2 gives `{ rover_index: 0, commands: "LMLM" }` as an example; field names `rover_index` and `commands` are taken from that example but are not formally specified in the architecture)
* The Mission Service calls `POST /api/v1/commands/parse` on the Command Service with the raw string `"LMLMLMLMM"`
* Assumption: The Command Service responds HTTP 200 with `{ "operations": ["TURN_LEFT", "MOVE_FORWARD", "TURN_LEFT", "MOVE_FORWARD", "TURN_LEFT", "MOVE_FORWARD", "TURN_LEFT", "MOVE_FORWARD", "MOVE_FORWARD"] }` (response field name `operations` and envelope are not specified by the architecture)
* The Command Form shows no error message

---

#### SCENARIO 2: Submit a valid single-character command

**Scenario ID**: COMMAND-STORY-001-S2

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `1 2 N`
* The player types command string `M` for Rover 0

**WHEN**
* The player submits the Command Form

**THEN**
* Assumption: The Frontend sends `POST /api/v1/session/commands` with body `{ "rover_index": 0, "commands": "M" }`
* The Mission Service calls `POST /api/v1/commands/parse` with `"M"`
* Assumption: The Command Service responds HTTP 200 with `{ "operations": ["MOVE_FORWARD"] }`
* The Command Form shows no error message

---

#### SCENARIO 3: Submit a command string containing only turn commands

**Scenario ID**: COMMAND-STORY-001-S3

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `0 0 N`
* The player types command string `LR` for Rover 0

**WHEN**
* The player submits the Command Form

**THEN**
* Assumption: The Frontend sends `POST /api/v1/session/commands` with body `{ "rover_index": 0, "commands": "LR" }`
* The Mission Service calls `POST /api/v1/commands/parse` with `"LR"`
* Assumption: The Command Service responds HTTP 200 with `{ "operations": ["TURN_LEFT", "TURN_RIGHT"] }`
* The Command Form shows no error message

---

#### SCENARIO 4: Submit a command string with no active session

**Scenario ID**: COMMAND-STORY-001-S4

**GIVEN**
* No active session exists

**WHEN**
* Assumption: `POST /api/v1/session/commands` is called with body `{ "rover_index": 0, "commands": "M" }`

**THEN**
* The Mission Service returns HTTP 404 with `{ "error": "SESSION_NOT_FOUND" }` (Chapter 8.3 defines `SessionNotFoundError` -> 404)
* The Frontend displays the error to the player
* No call is made to the Command Service

---

### Frontend Stories

#### COMMAND-FE-001.1: Command Form collects a command string per rover and submits it

**Parent**: COMMAND-STORY-001
**Component**: Command Form (05-building-block-view.md, Chapter 5.2)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): Command Form responsibility; `Command Form -> API Client -> POST /api/v1/session/commands`
* Chapter 6.2 (06-runtime-view.md): Execute Commands, Happy Path, step 1 (player types command string and submits via Command Form)
* Chapter 8.3 (08-cross-cutting-concepts.md): Frontend API Client surfaces `detail` field on non-2xx responses

AS A Player
I WANT a form that lets me select a rover and enter a command string
SO THAT I can submit commands one rover at a time and see errors clearly if the submission fails

##### SCENARIO 1: Command Form submits a valid command string

**Scenario ID**: COMMAND-FE-001.1-S1

**GIVEN**
* An active session exists with two rovers
* The Command Form is rendered with Rover 0 selected and command string `LMLMLMLMM` entered

**WHEN**
* The player clicks Submit

**THEN**
* Assumption: The API Client is called with `POST /api/v1/session/commands` and body `{ "rover_index": 0, "commands": "LMLMLMLMM" }` (field names are not formally specified by the architecture)
* The API Client receives a non-error response from the backend
* The Command Form shows no error message

##### SCENARIO 2: Command Form displays error on session not found

**Scenario ID**: COMMAND-FE-001.1-S2

**GIVEN**
* No active session exists
* The Command Form is rendered

**WHEN**
* The player submits a command string and the API Client returns HTTP 404 with `{ "error": "SESSION_NOT_FOUND", "detail": "No active session" }`

**THEN**
* The Command Form displays the detail string from the error body (Chapter 8.3 defines `SessionNotFoundError` -> 404 and `SESSION_NOT_FOUND`; Assumption: the `detail` text is "No active session" - the architecture does not specify the exact message)
* The form remains open and the player can retry after creating a session

---

### Backend Stories

#### COMMAND-BE-001.1: Command Parser translates a valid command string into an Operation list

**Parent**: COMMAND-STORY-001
**Service**: Command Service (`127.0.0.1:8001`)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): Command Parser domain component; `POST /api/v1/commands/parse`; translates raw string into ordered `Operation` list; `Operation` enum values `TURN_LEFT`, `TURN_RIGHT`, `MOVE_FORWARD`
* Chapter 6.2 (06-runtime-view.md): Execute Commands, Happy Path, steps 3-4
* Chapter 8.2 (08-cross-cutting-concepts.md): Domain validation in Command Parser

AS A Developer
I WANT the Command Service `POST /api/v1/commands/parse` endpoint to translate every `L`, `R`, and `M` character into the corresponding `Operation` value and return the ordered list
SO THAT the Mission Service receives a typed, ordered sequence it can pass to the Simulation Service one operation at a time

##### SCENARIO 1: Parse a multi-character command string

**Scenario ID**: COMMAND-BE-001.1-S1

**GIVEN**
* Assumption: Request body `{ "commands": "LMLMLMLMM" }` (the endpoint accepts a raw command string; field name `commands` is not formally specified by the architecture)

**WHEN**
* `POST /api/v1/commands/parse` is called on the Command Service directly (internal call from Mission Service)

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "operations": ["TURN_LEFT", "MOVE_FORWARD", "TURN_LEFT", "MOVE_FORWARD", "TURN_LEFT", "MOVE_FORWARD", "TURN_LEFT", "MOVE_FORWARD", "MOVE_FORWARD"] }` (Chapter 6.2 step 4 confirms the ordered `Operation` list is returned; field name `operations` and the exact response envelope are not specified by the architecture)

##### SCENARIO 2: Parse the `L` character

**Scenario ID**: COMMAND-BE-001.1-S2

**GIVEN**
* Assumption: Request body `{ "commands": "L" }` (field name `commands` is not formally specified by the architecture)

**WHEN**
* `POST /api/v1/commands/parse` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "operations": ["TURN_LEFT"] }` (field name `operations` and envelope are not specified by the architecture)

##### SCENARIO 3: Parse the `R` character

**Scenario ID**: COMMAND-BE-001.1-S3

**GIVEN**
* Assumption: Request body `{ "commands": "R" }`

**WHEN**
* `POST /api/v1/commands/parse` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "operations": ["TURN_RIGHT"] }`

##### SCENARIO 4: Parse the `M` character

**Scenario ID**: COMMAND-BE-001.1-S4

**GIVEN**
* Assumption: Request body `{ "commands": "M" }`

**WHEN**
* `POST /api/v1/commands/parse` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "operations": ["MOVE_FORWARD"] }`

##### SCENARIO 5: Preserves the order of operations exactly

**Scenario ID**: COMMAND-BE-001.1-S5

**GIVEN**
* Assumption: Request body `{ "commands": "RML" }`

**WHEN**
* `POST /api/v1/commands/parse` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "operations": ["TURN_RIGHT", "MOVE_FORWARD", "TURN_LEFT"] }` in that exact order

---

#### COMMAND-BE-001.2: Mission Service loads the session and calls the Command Service parse endpoint

**Parent**: COMMAND-STORY-001
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): `POST /api/v1/session/commands`; Mission Service (app) loads session via SessionRepository; HTTP Client calls `POST /api/v1/commands/parse`; returns ordered `Operation` list (Chapter 6.2 steps 3-4)
* Chapter 6.2 (06-runtime-view.md): Execute Commands, Happy Path, steps 1-4 (parse phase only; simulation loop and step recording covered in SIMULATION-STORY-001)
* Chapter 8.3 (08-cross-cutting-concepts.md): `SessionNotFoundError` -> HTTP 404, error code `SESSION_NOT_FOUND`

AS A Developer
I WANT the Mission Service `POST /api/v1/session/commands` endpoint to load the active session and call `POST /api/v1/commands/parse` on the Command Service, receiving the ordered `Operation` list in return
SO THAT the parse phase is verified independently before the simulation loop (covered in SIMULATION-STORY-001) is added

##### SCENARIO 1: Mission Service loads session and receives Operation list from Command Service

**Scenario ID**: COMMAND-BE-001.2-S1

**GIVEN**
* An active session exists in InMemorySessionRepository with plateau `5 5`, Rover 0 at `1 2 N`
* Assumption: Request body `{ "rover_index": 0, "commands": "LMLMLMLMM" }` (field names are not formally specified by the architecture)

**WHEN**
* `POST /api/v1/session/commands` is called on the Mission Service (via gateway)

**THEN**
* The Mission Service loads the session from InMemorySessionRepository
* The Mission Service calls `POST /api/v1/commands/parse` on the Command Service with the raw string `"LMLMLMLMM"`
* Assumption: The Command Service returns HTTP 200 with `{ "operations": ["TURN_LEFT", "MOVE_FORWARD", "TURN_LEFT", "MOVE_FORWARD", "TURN_LEFT", "MOVE_FORWARD", "TURN_LEFT", "MOVE_FORWARD", "MOVE_FORWARD"] }`
* The Mission Service holds the 9-element `Operation` list ready for the simulation loop (simulation loop, step recording, and response with rover states are covered in SIMULATION-STORY-001)

##### SCENARIO 2: Returns 404 when no session exists

**Scenario ID**: COMMAND-BE-001.2-S2

**GIVEN**
* No active session in InMemorySessionRepository
* Assumption: Request body `{ "rover_index": 0, "commands": "M" }`

**WHEN**
* `POST /api/v1/session/commands` is called

**THEN**
* HTTP 404 is returned with `{ "error": "SESSION_NOT_FOUND" }` (Chapter 8.3)
* No call is made to the Command Service

---

### Infrastructure Stories

Test execution in Docker is defined once in MISSION-INFRA-001.5 and applies to all services. The stories below cover deployment, statelessness, events, and logging for the Command Service only.

#### COMMAND-INFRA-001.1: Deploy the Command Service inside the single container

**Parent**: COMMAND-STORY-001
**Service**: Command Service (uvicorn on `127.0.0.1:8001`)
**Architecture references**:
* Chapter 7.1 (07-deployment-view.md): Single Docker image; supervisord starts uvicorn (Command Service) on `127.0.0.1:8001`; nginx proxies `/api/v1/commands*` to `http://127.0.0.1:8001`; `docker build -t mars-rover .` and `docker run -p 8080:8080 mars-rover`
* Chapter 7.3 (07-deployment-view.md): Source `src/command/`, tests `tests/command/`; root multi-stage Dockerfile; `runtime` stage is the default build target
* Chapter 8.5 (08-cross-cutting-concepts.md): `LOG_LEVEL` default `INFO`; `UVICORN_HOST` default `127.0.0.1`; `UVICORN_PORT` default `8001` for Command Service
* ADR-011 (09-architecture-decisions.md): Single-container deployment; supervisord as PID 1; Docker Compose removed; loopback binding keeps uvicorn unreachable from outside the container

AS A Developer
I WANT the Command Service to run as a uvicorn process supervised by supervisord inside the single Docker container, bound to `127.0.0.1:8001`
SO THAT the Mission Service can call `POST /api/v1/commands/parse` on it via the loopback and no port is exposed directly to the host

##### SCENARIO 1: Command Service starts and is reachable from the Mission Service

**Scenario ID**: COMMAND-INFRA-001.1-S1

**GIVEN**
* The root `Dockerfile` `runtime` stage is used (default target)
* Assumption: `supervisord.conf` starts uvicorn for the Command Service on `127.0.0.1:8001` with `LOG_LEVEL=INFO`, `UVICORN_HOST=127.0.0.1`, `UVICORN_PORT=8001` (Chapter 8.5 defaults)
* The container is started: `docker build -t mars-rover .` then `docker run -p 8080:8080 mars-rover`
* Assumption: Probe body `{ "commands": "M" }` (request field name is not formally specified by the architecture)

**WHEN**
* The Mission Service calls `POST http://127.0.0.1:8001/api/v1/commands/parse` with the probe body from inside the container

**THEN**
* HTTP 200 is returned, confirming the Command Service uvicorn process is running and reachable on the loopback from within the same container

##### SCENARIO 2: Command Service port is not reachable from the host

**Scenario ID**: COMMAND-INFRA-001.1-S2

**GIVEN**
* The container is running with only port 8080 published (`-p 8080:8080`)

**WHEN**
* A TCP connection is attempted to `localhost:8001` from the host machine

**THEN**
* The connection is refused, confirming the uvicorn process is bound to `127.0.0.1` inside the container and is not reachable externally (Chapter 7.1)

---

#### COMMAND-INFRA-001.2: Command Service is stateless (no data store)

**Parent**: COMMAND-STORY-001
**Service**: Command Service (`127.0.0.1:8001`)
**Architecture references**:
* Chapter 5.1 (05-building-block-view.md): Command Service, "None (stateless)" under Data owned
* Chapter 5.2 (05-building-block-view.md): Command Service components contain no repository or storage component
* ADR-005 (09-architecture-decisions.md): In-process memory as the only state store; Command Service and Simulation Service are stateless

Not applicable for a persistent data store. The Command Service owns no state: it receives a command string, translates it, and returns the result. No repository, dict, or file is written.

AS A Developer
I WANT to confirm that the Command Service holds no state between requests
SO THAT it can be restarted without data-loss concerns and its statelessness is verifiable by test

##### SCENARIO 1: Command Service retains no state between requests

**Scenario ID**: COMMAND-INFRA-001.2-S1

**GIVEN**
* The container is running (`docker run -p 8080:8080 mars-rover`)
* Assumption: The Mission Service has called `POST http://127.0.0.1:8001/api/v1/commands/parse` with `{ "commands": "LMR" }` and received `[TURN_LEFT, MOVE_FORWARD, TURN_RIGHT]`

**WHEN**
* The container is stopped and restarted: `docker run -p 8080:8080 mars-rover`
* Assumption: `POST http://127.0.0.1:8001/api/v1/commands/parse` is called again with `{ "commands": "M" }`

**THEN**
* HTTP 200 is returned with `[MOVE_FORWARD]`, confirming the Command Service has no memory of the previous request and behaves identically after restart

---

#### COMMAND-INFRA-001.3: No event bus (synchronous REST only)

**Parent**: COMMAND-STORY-001
**Service**: Command Service (`127.0.0.1:8001`)
**Architecture references**:
* ADR-009 (09-architecture-decisions.md): Synchronous REST for inter-service communication; no message broker
* ADR-011 (09-architecture-decisions.md): Single container; no Docker Compose; no broker process

Not applicable. ADR-009 explicitly rejects a message broker. The Command Service receives synchronous HTTP calls from the Mission Service only. See MISSION-INFRA-001.3 for the full rationale.

AS A Developer
I WANT to confirm that the Command Service participates in no asynchronous messaging and responds only within the synchronous request-response cycle
SO THAT the absence of a broker is verified for this service and the four-process boundary of ADR-011 is preserved

##### SCENARIO 1: Command parsing involves no asynchronous messaging

**Scenario ID**: COMMAND-INFRA-001.3-S1

**GIVEN**
* The container is running (`docker run -p 8080:8080 mars-rover`)

**WHEN**
* Assumption: `POST http://127.0.0.1:8001/api/v1/commands/parse` is called with `{ "commands": "LMR" }`

**THEN**
* The parse response is returned synchronously within the same HTTP request-response cycle
* `docker logs <container>` shows no output from a broker process (no RabbitMQ, Kafka, or Redis log lines appear)

---

#### COMMAND-INFRA-001.4: Logging observability for the Command Service

**Parent**: COMMAND-STORY-001
**Service**: Command Service (`127.0.0.1:8001`)
**Architecture references**:
* Chapter 8.4 (08-cross-cutting-concepts.md): All FastAPI services log incoming request method and path, response status, and latency via uvicorn access log to stdout; supervisord forwards all process output to stdout; observable via `docker logs`; `LOG_LEVEL` env var (default `INFO`)
* ADR-011 (09-architecture-decisions.md): supervisord configured to redirect all process output to stdout; logs visible via `docker logs`

AS A Developer
I WANT the Command Service to emit uvicorn access log lines to stdout for each request
SO THAT I can observe parse requests and their outcomes using `docker logs <container>`

**Note**: Chapter 8.4 defines application-level `INFO` logging only for the Mission Service ("Session created/reset; command string received; each step result"). The Command Service is covered only by the uvicorn access log. No `/health` endpoint is defined for any service (gap noted in MISSION-INFRA-001.4).

##### SCENARIO 1: Command parse request is logged

**Scenario ID**: COMMAND-INFRA-001.4-S1

**GIVEN**
* The container is running with `LOG_LEVEL=INFO` (default per Chapter 8.5)

**WHEN**
* Assumption: The Mission Service calls `POST http://127.0.0.1:8001/api/v1/commands/parse` with `{ "commands": "LMR" }` and returns HTTP 200

**THEN**
* `docker logs <container>` shows a uvicorn access log line containing `POST /api/v1/commands/parse` and status `200`

---

### Implementation Order

1. COMMAND-INFRA-001.1: Configure the Command Service uvicorn process in `supervisord.conf` and the root `Dockerfile` `runtime` stage; verify it is reachable on `127.0.0.1:8001` from within the container
2. COMMAND-INFRA-001.2: Confirm Command Service is stateless (no repository; restart-and-call test)
3. COMMAND-INFRA-001.3: Confirm no event bus (verify `docker logs` output after a parse call)
4. COMMAND-INFRA-001.4: Confirm uvicorn access log output via `docker logs <container>`
5. (Shared) MISSION-INFRA-001.5: Test execution in Docker - defined once in MISSION-STORY-001; no new story needed here
6. COMMAND-BE-001.1: Implement `POST /api/v1/commands/parse` with Command Parser domain logic
7. COMMAND-BE-001.2: Implement `POST /api/v1/session/commands` on the Mission Service (load the session and call the Command Service parse endpoint; simulation loop is in SIMULATION-STORY-001)
8. COMMAND-FE-001.1: Implement Command Form with API Client call and error display
9. COMMAND-STORY-001 end-to-end verification: Player submits `LMLMLMLMM` for Rover 0 on plateau `5 5` from `1 2 N`, the Command Service parses the string and returns 9 operations, the Command Form shows no error (COMMAND-STORY-001-S1)

---

## COMMAND-STORY-002: Reject Unknown Command Characters

**Priority**: Supporting (80%)
**Features**: F-3 (Command execution)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): Command Parser domain component raises `UnknownCommandError` on unrecognised characters; `POST /api/v1/commands/parse`
* Chapter 8.2 (08-cross-cutting-concepts.md): Domain validation in Command Parser; `UnknownCommandError` mapped to HTTP 422 with body `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character 'X' at position 2" }`; Frontend displays `detail` string
* Chapter 8.3 (08-cross-cutting-concepts.md): `UnknownCommandError` -> HTTP 422, error code `UNKNOWN_COMMAND`; no stack trace exposed; API Client surfaces `detail` field on non-2xx responses
* Chapter 10.2 (10-quality-requirements.md): QS-07 - Player submits `"LMX"`; HTTP 422 returned; `detail` identifies the invalid character and its position; session state unchanged

AS A Player
I WANT to see a clear error message identifying the unrecognised character and its position when I submit a command string with an invalid character
SO THAT I know exactly what to fix before resubmitting

---

### Scenarios

#### SCENARIO 1: Command string with one unknown character at position 2 (QS-07)

**Scenario ID**: COMMAND-STORY-002-S1

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `1 2 N`
* The player has entered command string `LMX` for Rover 0

**WHEN**
* The player submits the Command Form

**THEN**
* The Mission Service returns HTTP 422 (Chapter 8.3)
* The error body contains `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character 'X' at position 2" }` (Chapter 8.2 gives this exact example)
* The Command Form displays the detail string `"Unrecognised character 'X' at position 2"` (Chapter 8.2: Frontend displays `detail` string)
* Rover 0 position and the session state are unchanged (Chapter 10.2 QS-07)

---

#### SCENARIO 2: Command string consisting entirely of unknown characters

**Scenario ID**: COMMAND-STORY-002-S2

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `0 0 N`
* The player has entered command string `XYZ` for Rover 0

**WHEN**
* The player submits the Command Form

**THEN**
* HTTP 422 is returned
* Assumption: The error body contains `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character 'X' at position 0" }` (the architecture specifies the first unrecognised character triggers `UnknownCommandError`; position 0 for the first character - the architecture does not specify whether parsing continues after the first error)
* The Command Form displays the detail string
* Session state is unchanged

---

#### SCENARIO 3: Unknown character in the middle of an otherwise valid string

**Scenario ID**: COMMAND-STORY-002-S3

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `2 2 N`
* The player has entered command string `LM2M` for Rover 0

**WHEN**
* The player submits the Command Form

**THEN**
* HTTP 422 is returned
* Assumption: The error body contains `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character '2' at position 2" }` (architecture error body format from Chapter 8.2; character `2` is not in `L`, `R`, `M`)
* The Command Form displays the detail string
* Session state is unchanged; no operations are applied to Rover 0

---

#### SCENARIO 4: Valid command string is accepted after a rejected one

**Scenario ID**: COMMAND-STORY-002-S4

**GIVEN**
* An active session exists with plateau `5 5`, Rover 0 at `2 2 N`
* The player first submits `LX` (rejected) and then submits `LM` (valid)

**WHEN**
* The player submits the Command Form with `LM` after the previous error

**THEN**
* Assumption: HTTP 200 is returned for the second submission
* Rover 0 is at `1 2 W` (TURN_LEFT from `N` gives `W`; MOVE_FORWARD heading `W` decrements x: `2 2 W` -> `1 2 W`)
* The Command Form shows no error message

---

### Frontend Stories

#### COMMAND-FE-002.1: Command Form displays UNKNOWN_COMMAND error detail to the player

**Parent**: COMMAND-STORY-002
**Component**: Command Form, API Client (05-building-block-view.md, Chapter 5.2)
**Architecture references**:
* Chapter 8.2 (08-cross-cutting-concepts.md): Frontend displays the `detail` string to the player rather than a generic failure message
* Chapter 8.3 (08-cross-cutting-concepts.md): API Client reads JSON error body and surfaces `detail` field on non-2xx response; no raw HTTP status codes shown to the player
* Chapter 10.2 (10-quality-requirements.md): QS-07 - Frontend renders the `detail` string; session state unchanged

AS A Player
I WANT the Command Form to show the exact error detail from the server when my command string contains an unrecognised character
SO THAT I can identify and correct the bad character without guessing

##### SCENARIO 1: Command Form shows detail from UNKNOWN_COMMAND response

**Scenario ID**: COMMAND-FE-002.1-S1

**GIVEN**
* An active session exists; the Command Form is rendered with Rover 0 selected and `LMX` entered
* Assumption: The API Client receives HTTP 422 with body `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character 'X' at position 2" }` from `POST /api/v1/session/commands`

**WHEN**
* App processes the error response from the API Client

**THEN**
* The Command Form renders the string `"Unrecognised character 'X' at position 2"` as an error message (Chapter 8.2)
* No raw status code or stack trace is shown (Chapter 8.3)
* The form input is not cleared; the player can edit and resubmit

##### SCENARIO 2: Command Form clears the error when the player resubmits a valid string

**Scenario ID**: COMMAND-FE-002.1-S2

**GIVEN**
* The Command Form is showing error `"Unrecognised character 'X' at position 2"` after a previous failed submission
* Assumption: The player edits the input to `LM` and the API Client returns HTTP 200

**WHEN**
* The player resubmits the Command Form with `LM`

**THEN**
* The error message is no longer displayed
* No error message is shown to the player

---

### Backend Stories

#### COMMAND-BE-002.1: Command Parser raises UnknownCommandError for unrecognised characters

**Parent**: COMMAND-STORY-002
**Service**: Command Service (`127.0.0.1:8001`)
**Architecture references**:
* Chapter 5.2 (05-building-block-view.md): Command Parser domain component raises `UnknownCommandError` on unrecognised characters
* Chapter 8.2 (08-cross-cutting-concepts.md): Domain validation in Command Parser; `UnknownCommandError` mapped to HTTP 422 with `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character 'X' at position 2" }`
* Chapter 8.3 (08-cross-cutting-concepts.md): `UnknownCommandError` -> HTTP 422, error code `UNKNOWN_COMMAND`; global exception handler catches domain exceptions; no stack trace exposed

AS A Developer
I WANT the Command Service `POST /api/v1/commands/parse` endpoint to return HTTP 422 with `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character '<c>' at position <n>" }` when the input contains any character outside `L`, `R`, `M`
SO THAT the Mission Service receives a typed error it can propagate to the player via the HTTP Client

##### SCENARIO 1: Single unknown character at position 2 triggers 422 (QS-07)

**Scenario ID**: COMMAND-BE-002.1-S1

**GIVEN**
* Assumption: Request body `{ "commands": "LMX" }` (field name `commands` from COMMAND-BE-001.1)

**WHEN**
* `POST /api/v1/commands/parse` is called on the Command Service

**THEN**
* HTTP 422 is returned
* Response body is `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character 'X' at position 2" }` (Chapter 8.2 gives this exact body)

##### SCENARIO 2: Unknown character at position 0

**Scenario ID**: COMMAND-BE-002.1-S2

**GIVEN**
* Assumption: Request body `{ "commands": "ZLM" }`

**WHEN**
* `POST /api/v1/commands/parse` is called

**THEN**
* HTTP 422 is returned
* Assumption: Response body is `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character 'Z' at position 0" }` (format from Chapter 8.2; position 0 for the first character)

##### SCENARIO 3: Unknown character in a string with valid characters on both sides

**Scenario ID**: COMMAND-BE-002.1-S3

**GIVEN**
* Assumption: Request body `{ "commands": "LM2M" }`

**WHEN**
* `POST /api/v1/commands/parse` is called

**THEN**
* HTTP 422 is returned
* Assumption: Response body is `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character '2' at position 2" }` (digit `2` is not in `L`, `R`, `M`)

##### SCENARIO 4: Lowercase valid letters are rejected (commands are case-sensitive)

**Scenario ID**: COMMAND-BE-002.1-S4

**GIVEN**
* Assumption: Request body `{ "commands": "lmr" }` (lowercase letters are not in the defined command set `L`, `R`, `M`)

**WHEN**
* `POST /api/v1/commands/parse` is called

**THEN**
* HTTP 422 is returned
* Assumption: Response body is `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character 'l' at position 0" }` (Chapter 8.2 defines command characters as `L/R/M`; lowercase variants are not listed; this is an Assumption about case-sensitivity)

##### SCENARIO 5: Empty command string is accepted as zero operations

**Scenario ID**: COMMAND-BE-002.1-S5

**GIVEN**
* Assumption: Request body `{ "commands": "" }` (empty string contains no characters; no unknown characters are present)

**WHEN**
* `POST /api/v1/commands/parse` is called

**THEN**
* HTTP 200 is returned
* Assumption: Response body is `{ "operations": [] }` (the empty string parses to an empty operation list; no `UnknownCommandError` is raised because there are no characters to reject - the architecture does not explicitly address this case; flagged as a gap: the architecture does not state whether an empty command string is valid or should be rejected at schema validation level)

---

#### COMMAND-BE-002.2: Mission Service propagates UNKNOWN_COMMAND error to the player

**Parent**: COMMAND-STORY-002
**Service**: Mission Service (`127.0.0.1:8000`)
**Architecture references**:
* Chapter 8.3 (08-cross-cutting-concepts.md): Non-2xx from downstream service causes HTTP Client to raise `DownstreamError(status, body)`; Mission API Router returns HTTP 502 Bad Gateway
* Chapter 10.2 (10-quality-requirements.md): QS-07 - HTTP 422 is returned end-to-end with `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character 'X' at position 2" }`
* Chapter 5.2 (05-building-block-view.md): Mission Service HTTP Client wraps `httpx` calls; handles non-2xx responses

**Gap**: Chapter 8.3 maps every non-2xx downstream response to HTTP 502 via `DownstreamError`. QS-07 (Chapter 10.2) requires HTTP 422 with the `UNKNOWN_COMMAND` body to reach the player end-to-end. These two sections contradict each other. Recommended architecture change: the HTTP Client should detect a downstream 422 with a known error code (e.g. `UNKNOWN_COMMAND`) and re-raise it as a typed domain exception (e.g. `UnknownCommandError`) rather than a generic `DownstreamError`. The Mission API Router would then map `UnknownCommandError` to HTTP 422, consistent with QS-07. This requires a targeted amendment to Chapter 8.3 and the HTTP Client component in Chapter 5.2.

AS A Developer
I WANT the Mission Service to return HTTP 422 with the `UNKNOWN_COMMAND` body from the Command Service when that service rejects an unrecognised character
SO THAT the player receives the exact error detail and knows which character to fix

##### SCENARIO 1: Mission Service returns HTTP 422 with UNKNOWN_COMMAND body when Command Service rejects the string

**Scenario ID**: COMMAND-BE-002.2-S1

**GIVEN**
* An active session in InMemorySessionRepository with plateau `5 5`, Rover 0 at `1 2 N`
* Assumption: `POST /api/v1/session/commands` is called with `{ "rover_index": 0, "commands": "LMX" }`

**WHEN**
* The Mission Service calls `POST /api/v1/commands/parse` and the Command Service returns HTTP 422 with `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character 'X' at position 2" }`

**THEN**
* The Mission Service returns HTTP 422 with body `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character 'X' at position 2" }` (QS-07, Chapter 10.2; requires the architecture change described in the Gap above)
* The session state is unchanged: no operations applied, no steps recorded in InMemorySessionRepository

---

### Infrastructure Stories

#### COMMAND-INFRA-002.1: Rejected parse is visible in the Command Service access log

**Parent**: COMMAND-STORY-002
**Service**: Command Service (`127.0.0.1:8001`)
**Architecture references**:
* Chapter 8.4 (08-cross-cutting-concepts.md): All FastAPI services log incoming request method and path, response status, and latency via the uvicorn access log to stdout; supervisord forwards all process output to stdout; observable via `docker logs`
* COMMAND-INFRA-001.4: establishes uvicorn access log observability for the Command Service; this sub-story adds only the 422 case

AS A Developer
I WANT a rejected parse request to appear in the Command Service logs with its response status
SO THAT I can observe rejected command strings using `docker logs <container>` without adding any new logging configuration

##### SCENARIO 1: Rejected parse of `LMX` is logged with status 422

**Scenario ID**: COMMAND-INFRA-002.1-S1

**GIVEN**
* The container is running with `LOG_LEVEL=INFO` (default per Chapter 8.5)
* Assumption: The Command Service is configured (or stubbed) to return HTTP 422 with `{ "error": "UNKNOWN_COMMAND", "detail": "Unrecognised character 'X' at position 2" }` when it receives a parse request containing `LMX` (the actual domain logic is added in COMMAND-BE-002.1; this GIVEN can be verified first with a FastAPI TestClient test that injects a 422 response)

**WHEN**
* `docker logs <container>` is read after the Command Service processes the request

**THEN**
* The output shows a uvicorn access log line for `POST /api/v1/commands/parse` with status `422` (Chapter 8.4: services log the response status via the uvicorn access log)

The deployment (COMMAND-INFRA-001.1), statelessness (COMMAND-INFRA-001.2), event bus absence (COMMAND-INFRA-001.3), general access log setup (COMMAND-INFRA-001.4), and test execution in Docker (MISSION-INFRA-001.5) apply unchanged. No other INFRA sub-stories are required for this story.

---

### Implementation Order

1. COMMAND-INFRA-002.1: Verify that a rejected parse of `LMX` produces a uvicorn access log line with status 422 in `docker logs <container>` (Assumption: test with a stubbed or real Command Service returning HTTP 422; no new configuration beyond COMMAND-INFRA-001.4)
2. COMMAND-BE-002.1: Extend Command Parser domain in Command Service to raise `UnknownCommandError` with character and position on any non-`L`/`R`/`M` character; extend API Router global exception handler to map it to HTTP 422 with `{ "error": "UNKNOWN_COMMAND", "detail": "..." }` (builds on COMMAND-BE-001.1)
3. COMMAND-BE-002.2: Amend the Mission Service HTTP Client so a downstream 422 with error code `UNKNOWN_COMMAND` is re-raised as a typed domain exception instead of a generic `DownstreamError`; the Mission API Router maps it to HTTP 422 with the body passed through (requires the Chapter 8.3 architecture change described in the Gap; builds on COMMAND-BE-001.2)
4. COMMAND-FE-002.1: Extend Command Form and API Client to display `detail` from `UNKNOWN_COMMAND` responses and clear it on a successful resubmission (builds on COMMAND-FE-001.1)
5. COMMAND-STORY-002 end-to-end verification: Player submits `LMX` for Rover 0; HTTP 422 is returned; Command Form displays `"Unrecognised character 'X' at position 2"`; session state unchanged (COMMAND-STORY-002-S1)
