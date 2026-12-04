# Changelog
All notable changes to this project are documented in this file.
The format is based on Keep a Changelog
(https://keepachangelog.com/en/1.1.0/) and this project adheres to
Semantic Versioning (https://semver.org/spec/v2.0.0.html).

## [Unreleased]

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

[Unreleased]: https://github.com/ddaniellasheryl-arch/tasktracker-api/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/ddaniellasheryl-arch/tasktracker-api/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/ddaniellasheryl-arch/tasktracker-api/releases/tag/v0.1.0
