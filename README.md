[![CI](https://github.com/ddaniellasheryl-arch/tasktracker-api/actions/workflows/ci.yml/badge.svg)](https://github.com/ddaniellasheryl-arch/tasktracker-api/actions/workflows/ci.yml)

# TaskTracker API

A small REST service that manages a to-do list (create, list, complete tasks, health check).
It is the course project of **SWE 3402 – DevOps Laboratory**: the app is deliberately simple
so the delivery chain around it (tests, CI/CD, containers, Kubernetes, IaC, monitoring) is the focus.

## Requirements
- Ubuntu 22.04+ (native, VM or WSL2), Python 3.12, make, git

## Install and run
```bash
git clone git@github.com:ddaniellasheryl-arch/tasktracker-api.git
cd tasktracker-api
make install      # create .venv and install dependencies
make run          # http://127.0.0.1:5000
curl -s localhost:5000/health   # {"status":"ok","version":"0.1.0"}
```
Alternative: `./setup.sh --run` (checks Python >= 3.12, creates .venv, installs, starts).

## API
| Method | Path                   | Description                                   |
|--------|------------------------|-----------------------------------------------|
| GET    | `/health`              | status and version                            |
| GET    | `/tasks`               | list all tasks                                |
| GET    | `/tasks?done=true`     | list only completed tasks (`false`: open ones) |
| GET    | `/tasks/<id>`          | one task (200, or 404)                        |
| POST   | `/tasks`               | create a task (`{"title": ...}`)              |
| PATCH  | `/tasks/<id>/complete` | mark a task as done                           |
| DELETE | `/tasks/<id>`          | delete a task (204, or 404)                   |

Invalid requests return `400` with a message in the body: `POST /tasks` rejects a blank, non-string or over-120-character title, and `GET /tasks?done=` accepts only `true` or `false`.

## Makefile targets
| Target | Purpose |
|---|---|
| `make` / `make help` | list the targets |
| `make install` | create venv, install runtime + dev dependencies |
| `make run` | start the development server |
| `make test` | run the test suite |
| `make lint` | ruff + black checks |
| `make format` | auto-format the code |
| `make clean` | remove venv and caches |

## Team
- Daniella Sheryl (@ddaniellasheryl-arch) – worked individually (no partner assigned)
