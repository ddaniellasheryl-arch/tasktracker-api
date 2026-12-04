"""TaskTracker API - application factory."""

import logging
import os
from importlib.metadata import PackageNotFoundError, version

from flask import Flask

from app.tasks import bp as tasks_bp

try:
    __version__ = version("tasktracker-api")
except PackageNotFoundError:  # checkout or image without `pip install`
    __version__ = "0.0.0.dev0"


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        VERSION=os.environ.get("APP_VERSION", __version__),
        LOG_LEVEL=os.environ.get("LOG_LEVEL", "INFO").upper(),
    )
    app.config.update(config or {})
    logging.basicConfig(
        level=app.config["LOG_LEVEL"],
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    app.register_blueprint(tasks_bp)

    @app.get("/health")
    def health():
        return {"status": "ok", "version": app.config["VERSION"]}

    app.logger.info("TaskTracker %s starting", app.config["VERSION"])
    return app
