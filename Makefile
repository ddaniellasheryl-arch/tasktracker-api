.PHONY: help install run test lint format clean
.DEFAULT_GOAL := help
PY := .venv/bin/python
PIP := .venv/bin/pip

help:               ## show the available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-10s %s\n", $$1, $$2}'

install:            ## create venv and install runtime + dev dependencies
	test -d .venv || python3.12 -m venv .venv
	$(PIP) install --quiet -r requirements.txt -r requirements-dev.txt

run:                ## start the development server
	.venv/bin/flask --app app run --debug

test: ## tests with coverage gate (fails under 80%)
	$(PY) -m pytest --cov=app --cov-report=term-missing --cov-fail-under=80

lint:               ## static checks (TP3)
	.venv/bin/ruff check app tests && .venv/bin/black --check app tests

format:             ## auto-format the code
	.venv/bin/black app tests && .venv/bin/ruff check --fix app tests

clean:              ## remove venv and caches
	rm -rf .venv .pytest_cache .ruff_cache **/__pycache__
