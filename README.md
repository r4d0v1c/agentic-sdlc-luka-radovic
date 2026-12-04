# Mars Rover Mission Control

[![CI](https://github.com/r4d0v1c/agentic-sdlc-luka-radovic/actions/workflows/ci.yml/badge.svg)](https://github.com/r4d0v1c/agentic-sdlc-luka-radovic/actions/workflows/ci.yml)
[![Docs](https://github.com/r4d0v1c/agentic-sdlc-luka-radovic/actions/workflows/docs-deploy.yml/badge.svg)](https://r4d0v1c.github.io/agentic-sdlc-luka-radovic/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://github.com/r4d0v1c/agentic-sdlc-luka-radovic/blob/main/LICENSE)

The Mars Rover kata as a web application: deploy rovers on a plateau, send
them `L` / `R` / `M` commands, watch them move on a live grid and replay every
step. Built test first as the final project of the Agentic SDLC course, using a
set of Kiro CLI agents as a software factory.

**Documentation:** <https://r4d0v1c.github.io/agentic-sdlc-luka-radovic/>

![Mars Rover Mission Control running the kata sample](docs/images/mars-rover-ui.jpg)

## The Kata

A squad of rovers lands on a rectangular plateau on Mars. Each rover has a
position `x y` and a heading `N`, `E`, `S` or `W`. The lower left corner is
`0 0`, and the plateau `5 5` spans positions `0..5` on both axes (36 cells).

| Command | Effect |
|---------|--------|
| `L` | turn 90 degrees left |
| `R` | turn 90 degrees right |
| `M` | move one cell forward in the current heading |

Rovers move one after another. A move that would leave the plateau or drive
into another rover is rejected, the rover stays where it is and the rejection
is shown on the grid.

Sample (the one in the screenshot):

```text
Input                 Output
5 5
1 2 N  LMLMLMLMM      1 3 N
3 3 E  MMRMMRMRRM     5 1 E
```

## Features

- Create a session with a plateau and any number of rovers
- Send command strings to a selected rover
- Live plateau grid with axes, top-down rover icons and headings
- Out of bounds and collision rejections highlighted on the grid
- Rover status panel with the final `x y heading` of every rover
- Step by step replay of the whole mission (previous and next step)
- Clear validation messages for bad input (for example `LMX`)
- Clear errors when a service is down (`503`, `502`, `500`) or the server cannot be reached
- Session reset

## Quick Start

Requirement: [Docker](https://docs.docker.com/get-docker/). Nothing else is
needed on the host.

```bash
git clone https://github.com/r4d0v1c/agentic-sdlc-luka-radovic.git
cd agentic-sdlc-luka-radovic
./start.sh
```

Open <http://localhost:8080>.

`start.sh` checks that Docker is installed and running, builds the image,
starts the container and waits until the kata answers. On a Linux desktop it
also adds a **Mars Rover** icon to the Desktop that opens the app in the
default browser.

| Command | What it does |
|---------|--------------|
| `./start.sh` | build and start the kata on port 8080 |
| `./start.sh test` | run backend, frontend and end-to-end tests in Docker |
| `./start.sh logs` | follow the logs of the running kata |
| `./start.sh stop` | stop and remove the kata |
| `PORT=9090 ./start.sh` | use another host port |

Without the script:

```bash
docker build -t mars-rover .
docker run -p 8080:8080 mars-rover
```

## Architecture

The whole kata runs in **one Docker container**. nginx serves the React
frontend and routes `/api/v1/*` to three FastAPI services that listen only
inside the container; supervisord keeps all processes running.

```text
Browser ──► nginx :8080 ─┬─► /                      React frontend (static)
                         ├─► /api/v1/session*       Mission Service    :8000
                         ├─► /api/v1/commands/*     Command Service    :8001
                         └─► /api/v1/simulation/*   Simulation Service :8002

Mission Service calls Command Service (parse) and Simulation Service (move).
```

| Component | Responsibility |
|-----------|----------------|
| Mission Service | session lifecycle, orchestration, step history for replay |
| Command Service | parsing and validation of command strings |
| Simulation Service | rover movement, boundary and collision rules |
| Frontend | plateau form, command form, grid view, rover status, replay |

The full arc42 documentation (context, building blocks, runtime and deployment
views, ADRs, quality requirements, risks) is on the
[documentation site](https://r4d0v1c.github.io/agentic-sdlc-luka-radovic/).

### REST API

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/v1/session` | create a session (plateau and rovers) |
| `POST` | `/api/v1/session/commands` | send commands to one rover |
| `GET` | `/api/v1/session/history` | initial rovers and every step, for replay |
| `DELETE` | `/api/v1/session` | reset the session |
| `POST` | `/api/v1/commands/parse` | parse and validate a command string |
| `POST` | `/api/v1/simulation/move` | apply commands to rovers on a plateau |

## Tech Stack

| Area | Technology |
|------|------------|
| Backend | Python 3.12, FastAPI, Pydantic, Uvicorn |
| Frontend | React 18, TypeScript, Vite |
| Runtime | nginx, supervisord, one multi-stage Docker image |
| Tests | pytest, Vitest, React Testing Library, contract and end-to-end tests |
| Quality | black, isort, ruff, bandit, pre-commit |
| CI/CD | GitHub Actions, GitHub Pages |
| Docs | Sphinx, MyST, arc42 |

## Testing

Every scenario of every user story has a test named after its scenario ID
(for example `SIMULATION-BE-001.2-S1`). Three suites run in Docker:

| Suite | Where | Command |
|-------|-------|---------|
| Backend | pytest, in process | `docker build --target test -t mars-rover-test . && docker run --rm mars-rover-test` |
| Frontend | Vitest and React Testing Library | `docker build --target frontend-test -t mars-rover-frontend-test . && docker run --rm mars-rover-frontend-test` |
| End to end | pytest against the running container | `pytest tests/contract -m contract` |

`./start.sh test` runs all three in order.

## CI/CD

- **CI** ([ci.yml](https://github.com/r4d0v1c/agentic-sdlc-luka-radovic/blob/main/.github/workflows/ci.yml))
  runs on every push and pull request: lint, backend tests, frontend tests and
  end-to-end tests against the built runtime image.
- **Docs** ([docs-deploy.yml](https://github.com/r4d0v1c/agentic-sdlc-luka-radovic/blob/main/.github/workflows/docs-deploy.yml))
  builds the Sphinx site with warnings as errors and deploys it to GitHub Pages.
- **Pre-commit hooks** format and lint the code, check commit messages and run
  the backend, frontend and end-to-end suites in Docker before each commit, so
  only green commits reach the repository.

## Development Process

The project was built with Kiro CLI agents, each owning one stage of the
lifecycle:

| Agent | Role |
|-------|------|
| `git-agent` | branches, commit messages, pushes, pull requests |
| `architecture-agent` | arc42 architecture and ADRs |
| `requirements-agent` | user stories and Given/When/Then scenarios from the architecture |
| `cicd-agent` | Dockerfile, CI workflows, pre-commit hooks |
| `tdd-bdd-agent` | RED, GREEN, REFACTOR per scenario |
| `orchestrator-agent` | runs the story loop until the exit criteria hold |

Each story is implemented in the order INFRA, BE, FE, E2E. The orchestrator
loop hands one story at a time to `tdd-bdd-agent`, then checks it with
[verify-story.sh](https://github.com/r4d0v1c/agentic-sdlc-luka-radovic/blob/main/scripts/story-verification/verify-story.sh).
A story is done only when:

1. every scenario has a test that carries its ID,
2. every scenario has a commit that names it and changes its test,
3. backend, frontend and end-to-end suites pass,
4. the working tree is clean,
5. every frontend component is rendered by the app,
6. the layers were implemented in the INFRA, BE, FE, E2E order.

Then `git-agent` pushes the commits one by one, so CI runs on each of them.
Agent configurations are in
[.kiro/agents](https://github.com/r4d0v1c/agentic-sdlc-luka-radovic/tree/main/.kiro/agents).

## Project Structure

```text
.
├── src/
│   ├── mission/        Mission Service (sessions, orchestration, history)
│   ├── command/        Command Service (command parsing)
│   └── simulation/     Simulation Service (movement rules)
├── frontend/           React + TypeScript single page app
├── tests/              pytest suites per service, contract and E2E tests
├── docker/             nginx and supervisord configuration
├── docs/
│   ├── architecture/   arc42 chapters and diagrams
│   └── user-stories/   user stories with Given/When/Then scenarios
├── scripts/            git hooks and the story verification sensor
├── .kiro/agents/       Kiro CLI agent definitions
├── .github/workflows/  CI and documentation pipelines
├── Dockerfile          multi-stage build: tests, frontend build, runtime
└── start.sh            one command setup, run and test
```

## License

Released under the [MIT License](https://github.com/r4d0v1c/agentic-sdlc-luka-radovic/blob/main/LICENSE).

## Author

**Luka Radović**

If you're interested in collaborating, or have a suggestion, question or criticism about
this repository, you can reach me through any of these channels:

| Channel | Best for | Link |
|---------|----------|------|
| GitHub Issues | bug reports, feature ideas, remarks about the code, tests, docs or architecture | [Open an issue](https://github.com/r4d0v1c/agentic-sdlc-luka-radovic/issues) |
| GitHub Pull Requests | concrete improvements and fixes | [Open a pull request](https://github.com/r4d0v1c/agentic-sdlc-luka-radovic/pulls) |
| GitHub Profile | other projects and general contact | [r4d0v1c](https://github.com/r4d0v1c) |
| LinkedIn | professional networking and collaboration | [Luka Radović](https://www.linkedin.com/in/luka-radovi%C4%87-292068277/) |
| Email | collaboration proposals and private feedback | [lukarad9@gmail.com](mailto:lukarad9@gmail.com) |

All feedback is welcome, whether it is about the kata itself, the architecture
documentation, the test strategy or the agent-based development process.

