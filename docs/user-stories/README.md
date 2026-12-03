# User Stories: Mars Rover Kata

## Bounded Contexts

| Domain | Service | Responsibility | Architecture reference |
|--------|---------|----------------|------------------------|
| MISSION | Mission Service (`127.0.0.1:8000`) | Orchestrates end-to-end mission execution; holds the in-memory session (plateau, rovers, step history); calls Command Service and Simulation Service | Chapter 5.1, 5.2 (05-building-block-view.md) |
| COMMAND | Command Service (`127.0.0.1:8001`) | Parses raw command strings into ordered `Operation` lists; rejects unknown characters with `UnknownCommandError` | Chapter 5.1, 5.2 (05-building-block-view.md) |
| SIMULATION | Simulation Service (`127.0.0.1:8002`) | Applies a single `Operation` to a `Rover` given `Plateau` dimensions and occupied positions; returns new rover state or `CommandRejection` | Chapter 5.1, 5.2 (05-building-block-view.md) |

## Supporting Components (inside the single container)

All processes run inside a single Docker container (ADR-011). The container is built and started with:

```
docker build -t mars-rover .
docker run -p 8080:8080 mars-rover
```

| Component | Technology | Runs as | Responsibility |
|-----------|------------|---------|----------------|
| API Gateway / Static Server | nginx | Process under supervisord on `0.0.0.0:8080` (published to host as `localhost:8080`) | Single entry point; serves compiled React SPA as static files; proxies `/api/v1/session*` to `127.0.0.1:8000`, `/api/v1/commands*` to `127.0.0.1:8001`, `/api/v1/simulation*` to `127.0.0.1:8002` |
| Frontend | React 18, TypeScript, Vite | Compiled bundle of static files served by nginx; no own process or port | Renders plateau grid and rover icons; collects player input; drives step-by-step replay |

Chapter 7.1 (07-deployment-view.md): nginx routing rules and process table.

---

## Story Inventory

| ID | Title | Domain | Features | Priority | Status | File |
|----|-------|--------|----------|----------|--------|------|
| MISSION-STORY-001 | Create a session | MISSION | F-1, F-2, F-6 | Core | Implemented | [mission.md](mission.md) |
| MISSION-STORY-002 | Reject overlapping initial rover placement | MISSION | F-2 | Supporting | Merged into MISSION-STORY-001 (covered by MISSION-STORY-001-S3, MISSION-BE-001.1-S3, MISSION-FE-001.1-S2) | [mission.md](mission.md) |
| MISSION-STORY-003 | Step-by-step replay | MISSION | F-7, F-5, F-6 | Supporting | Implemented | [mission.md](mission.md) |
| MISSION-STORY-004 | Reset the session | MISSION | F-1, F-2 | Supporting | Implemented | [mission.md](mission.md) |
| COMMAND-STORY-001 | Submit a command string | COMMAND | F-3 | Supporting | Implemented | [command.md](command.md) |
| COMMAND-STORY-002 | Reject unknown command characters | COMMAND | F-3 | Supporting | Implemented | [command.md](command.md) |
| SIMULATION-STORY-001 | Rover turns and moves, final position reported | SIMULATION | F-3, F-5, F-6 | Core | Implemented | [simulation.md](simulation.md) |
| SIMULATION-STORY-002 | Reject out-of-bounds moves | SIMULATION | F-4 | Supporting | Implemented | [simulation.md](simulation.md) |
| SIMULATION-STORY-003 | Reject collision moves | SIMULATION | F-4 | Supporting | Implemented | [simulation.md](simulation.md) |
| MISSION-STORY-005 | Clear errors when a service fails | MISSION | F-3 | Supporting | Implemented | [mission.md](mission.md) |

MISSION-STORY-002 is not counted in the story total or the implementation order. The active story count is 9 (2 Core, 7 Supporting).

---

## Quality Scenario Coverage

| Quality scenario (Chapter 10) | Covered by |
|-------------------------------|------------|
| QS-01 Kata example produces exact output | SIMULATION-STORY-001 |
| QS-02 Collision is detected and recorded | SIMULATION-STORY-003 |
| QS-03 Out-of-bounds is detected and recorded | SIMULATION-STORY-002 |
| QS-04 Domain tests run without infrastructure | MISSION-INFRA-001.5 |
| QS-05 One-command startup | MISSION-INFRA-001.1, COMMAND-INFRA-001.1, SIMULATION-INFRA-001.1 (`docker build` and `docker run` start the whole system; `start.sh` wraps both) |
| QS-06 New command type requires localised changes | Design property, no runtime behaviour: the `Operation` enum and the parser in the Command Service plus the rules in the Simulation Service (COMMAND-BE-001.1, SIMULATION-BE-001.1) |
| QS-07 Invalid command string produces a clear error | COMMAND-STORY-002 |

---

## Pareto Progress

```
📊 Pareto Progress: 2/2 core stories (100% of 20% core stories)
🎯 Core functionality coverage: ~80% of 80% target

Supporting stories approved: 7/7
  COMMAND-STORY-001    Approved
  COMMAND-STORY-002    Approved
  SIMULATION-STORY-002 Approved
  SIMULATION-STORY-003 Approved
  MISSION-STORY-003    Approved
  MISSION-STORY-004    Approved
  MISSION-STORY-005    Approved
```

Test execution in Docker is defined once in MISSION-INFRA-001.5 (mission.md) and applies to all three backend services. COMMAND and SIMULATION bundles reference it by ID and do not redefine it.

---

## Dependency Notes

- SIMULATION-STORY-001 depends on COMMAND-STORY-001 (the parse endpoint and Mission Service parse phase must exist before the simulation loop can be implemented).
- MISSION-STORY-003 depends on SIMULATION-STORY-001 (steps are only recorded after the simulation loop is implemented).
- MISSION-STORY-004 depends on COMMAND-STORY-001 (MISSION-BE-004.1-S3 verifies that `POST /api/v1/session/commands` returns 404 after reset, which requires the commands endpoint to exist).
- MISSION-STORY-005 depends on SIMULATION-STORY-001 (the failures it maps happen in the parse and simulation calls of `POST /api/v1/session/commands`).

---

## Implementation Order

### Core stories (dependency order)

1. **MISSION-STORY-001**: Create a session
   - No dependencies.

2. **COMMAND-STORY-001**: Submit a command string
   - Depends on MISSION-STORY-001.
   - Prerequisite of SIMULATION-STORY-001: the parse endpoint (`COMMAND-BE-001.1`) and the Mission Service parse phase (`COMMAND-BE-001.2`) must be fully implemented before the simulation loop can be built.

3. **SIMULATION-STORY-001**: Rover turns and moves, final position reported
   - Depends on MISSION-STORY-001 and COMMAND-STORY-001.

### Supporting stories (dependency order, then value)

4. **COMMAND-STORY-002**: Reject unknown command characters
   - Depends on COMMAND-STORY-001 (extends the parse endpoint and Command Form error display).

5. **SIMULATION-STORY-002**: Reject out-of-bounds moves
   - Depends on SIMULATION-STORY-001 (extends the simulation loop and Grid View).

6. **SIMULATION-STORY-003**: Reject collision moves
   - Depends on SIMULATION-STORY-002 (extends the same rejection path with a different rejection reason).

7. **MISSION-STORY-003**: Step-by-step replay
   - Depends on SIMULATION-STORY-001 (steps are only present in the history after the simulation loop records them); depends on MISSION-STORY-001 (`GET /api/v1/session/history` reads from the same session).

8. **MISSION-STORY-004**: Reset the session
   - Depends on COMMAND-STORY-001 (MISSION-BE-004.1-S3 requires `POST /api/v1/session/commands` to exist); depends on MISSION-STORY-001 (uses `DELETE /api/v1/session` on the same session created in MISSION-STORY-001).

9. **MISSION-STORY-005**: Clear errors when a service fails
   - Depends on SIMULATION-STORY-001 (maps failures of the parse and simulation calls); cross-cutting error handling of Chapter 8.3.
