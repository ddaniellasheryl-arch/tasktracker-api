.PHONY: image up down logs scan help install run test lint format build clean sast audit ci
.DEFAULT_GOAL := help
PY := .venv/bin/python
PIP := .venv/bin/pip

help: ## show the available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-10s %s\n", $$1, $$2}'

install: ## create venv, install pinned deps and the package
	test -d .venv || python3.12 -m venv .venv
	$(PIP) install --quiet -r requirements.txt -r requirements-dev.txt
	$(PIP) install --quiet -e .

run: ## start the development server
	.venv/bin/flask --app app run --debug

test: ## tests with coverage gate (fails under 80%)
	$(PY) -m pytest --cov=app --cov-report=term-missing --cov-fail-under=80

lint: ## static checks, no modification
	.venv/bin/ruff check app tests
	.venv/bin/black --check app tests

format: ## rewrite files to the house style
	.venv/bin/black app tests
	.venv/bin/ruff check --fix app tests

sast: ## security linting of the application code
	.venv/bin/bandit -r app -ll

audit: ## known vulnerabilities in runtime dependencies
	.venv/bin/pip-audit -r requirements.txt

ci: lint test sast audit ## everything the pipeline checks

build: lint test ## quality gates, then wheel in dist/
	rm -rf dist build *.egg-info
	$(PY) -m build --wheel
	ls -l dist/

clean: ## remove venv, caches and build outputs
	rm -rf .venv .pytest_cache .ruff_cache .coverage dist build *.egg-info
	find . -name __pycache__ -type d -exec rm -rf {} +

IMAGE ?= tasktracker-api
TAG   ?= dev

image: ## build the production image
	docker build -t $(IMAGE):$(TAG) .

up: ## start the stack (API + PostgreSQL)
	docker compose up -d --build

down: ## stop the stack, keep the data
	docker compose down

logs: ## follow the API logs
	docker compose logs -f api

scan: ## HIGH/CRITICAL vulnerabilities of the image
	trivy image --severity HIGH,CRITICAL $(IMAGE):$(TAG)
