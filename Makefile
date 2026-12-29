.PHONY: k8s-validate load deploy-canary canary-share promote image up down logs scan help install run test lint format build clean sast audit ci lock cluster deploy rollback rollout-status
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

# ---- Kubernetes (TP6) ----
NS     ?= tasktracker
KIND   ?= tasktracker
KIMAGE ?= ghcr.io/ddaniellasheryl-arch/tasktracker-api
URL    ?= http://tasktracker.local/health
K      := kubectl -n $(NS)

k8s-validate: ## offline schema check, then client dry run
	kubeconform -strict -summary k8s/
	kubectl apply --dry-run=client -f k8s/

load: ## check that $(KIMAGE):$(TAG) is published (the kind node pulls it from GHCR)
	docker manifest inspect $(KIMAGE):$(TAG) >/dev/null

deploy-canary: load ## TAG=x.y.z on the canary Deployment (1 Pod)
	$(K) set image deployment/api-canary api=$(KIMAGE):$(TAG)
	$(K) scale deployment/api-canary --replicas=1
	$(K) rollout status deployment/api-canary --timeout=180s

canary-share: ## which versions answer 50 requests
	for i in $$(seq 1 50); do curl -s $(URL); echo; done \
	  | jq -r .version | sort | uniq -c

promote: load ## TAG=x.y.z on the 9 stable Pods, canary to 0
	$(K) set image deployment/api api=$(KIMAGE):$(TAG)
	$(K) annotate deployment/api --overwrite \
	  kubernetes.io/change-cause="promote $(TAG)"
	$(K) rollout status deployment/api --timeout=300s
	$(K) scale deployment/api-canary --replicas=0

lock: ## Recompile the lock files from the .in files
	.venv/bin/pip-compile --quiet requirements.in -o requirements.txt
	.venv/bin/pip-compile --quiet requirements-dev.in -o requirements-dev.txt
cluster: ## Create the kind cluster
	kind create cluster --name tasktracker --config cluster/kind-config.yaml

deploy: ## Apply the manifests (the real Secret is created separately, never committed)
	kubectl apply -f k8s/00-namespace.yaml
	kubectl apply -f k8s/configmap.yaml
	kubectl apply -f k8s/postgres.yaml
	kubectl apply -f k8s/api-deployment.yaml
	kubectl apply -f k8s/api-service.yaml
	kubectl apply -f k8s/api-ingress.yaml

rollback: ## Roll the api Deployment back to the previous revision
	kubectl -n tasktracker rollout undo deployment/api

rollout-status: ## Wait for the api Deployment rollout to finish
	kubectl -n tasktracker rollout status deployment/api
