# Changelog
All notable changes to this project are documented in this file.
The format is based on Keep a Changelog
(https://keepachangelog.com/en/1.1.0/) and this project adheres to
Semantic Versioning (https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.5.0] - 2026-12-04
### Added
- GET /health returns the service name (`service`).
- Continuous delivery: cd.yml deploys each release tag to Kubernetes as a canary, then promotes it, with approvals.
- Kubernetes: probe script, blue-green manifests, canary Deployment, Makefile targets.

## [0.4.0] - 2026-12-04
### Added
- GET /health also returns the name of the answering Pod (`pod`).
- Kubernetes manifests (kind cluster, namespace, ConfigMap, PostgreSQL, API Deployment, Service, Ingress).

## [0.3.0] - 2026-12-04
### Added
- Production container image: multi-stage, non-root (uid 1000), gunicorn, HEALTHCHECK, .dockerignore.
- PostgreSQL store selected by DATABASE_URL (psycopg 3, parameterised queries); in-memory store otherwise.
- Docker Compose stack (API + PostgreSQL) with health checks, service_healthy and a named volume.
- CI image job: build with layer cache, Trivy scan, push to GHCR on main and version tags.
- PostgreSQL integration tests run in CI through a service container.

### Changed
- Configuration read from the environment (APP_VERSION, LOG_LEVEL, DATABASE_URL).

### Security
- Upgrade Flask to 3.1.3 (PYSEC-2026-2151); patch libzstd1 in the image (CVE-2026-124851).

## [0.2.0] - 2026-12-04
### Added
- GET /tasks/<id> returns one task, or 404 (#3).
- Test suite with shared fixtures, unit and integration tests and an 80 % coverage gate (#6).
- ruff and black configuration, pre-commit hooks.
- Lock files generated with pip-tools; the service is packaged as a wheel (`make build`).

### Changed
- Titles are validated: must be a string, not blank, at most 120 characters.
- GET /health reports the version of the installed package.

## [0.1.0] - 2026-12-04
### Added
- GET /health reports the status and the version of the service.
- Create, list and complete tasks (GET, POST /tasks, PATCH complete).
- Delete a task with DELETE /tasks/<id> (#1).
- Filter the list with GET /tasks?done=true or false (#2).
- API section in the README, contribution guide, definition of done,
  issue and pull request templates.

[Unreleased]: https://github.com/ddaniellasheryl-arch/tasktracker-api/compare/v0.5.0...HEAD
[0.5.0]: https://github.com/ddaniellasheryl-arch/tasktracker-api/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/ddaniellasheryl-arch/tasktracker-api/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/ddaniellasheryl-arch/tasktracker-api/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/ddaniellasheryl-arch/tasktracker-api/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/ddaniellasheryl-arch/tasktracker-api/releases/tag/v0.1.0
