# ---- Stage 1: builder - dependencies in a virtual environment ----
FROM python:3.12-slim AS builder
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /build
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt \
 && pip uninstall -y pip && find /opt/venv -name __pycache__ -prune -exec rm -rf {} +

# ---- Stage 2: runtime - slim, non-root, health check ----
FROM python:3.12-slim AS runtime
ARG APP_VERSION=0.1.0
LABEL org.opencontainers.image.title="TaskTracker API" \
      org.opencontainers.image.source="https://github.com/ddaniellasheryl-arch/tasktracker-api"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    APP_VERSION=${APP_VERSION} LOG_LEVEL=INFO
# CVE-2026-124851 (HIGH): patched libzstd1 not yet in the upstream base image
RUN apt-get update \
 && apt-get install -y --no-install-recommends --only-upgrade libzstd1 \
 && apt-get clean \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/* /var/cache/debconf/*-old \
      /var/log/apt /var/log/dpkg.log /var/lib/dpkg/*-old
RUN useradd --create-home --uid 1000 app
WORKDIR /home/app
COPY --from=builder /opt/venv /opt/venv
COPY --chown=app:app app ./app
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/health', timeout=2)" || exit 1
CMD ["gunicorn", "-b", "0.0.0.0:8000", "--access-logfile", "-", "app:create_app()"]
