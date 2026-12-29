"""REST endpoints for tasks; the store is chosen by create_app()."""

from flask import Blueprint, abort, current_app, has_app_context, jsonify, request

from app.services import ValidationError, validate_title

bp = Blueprint("tasks", __name__, url_prefix="/tasks")


def _store():
    return current_app.extensions["store"]


def _not_found(task_id: int):
    abort(404, description=f"task {task_id} not found")


def reset_store() -> None:
    """Empty the current app's store (tests only); a no-op outside an app."""
    if has_app_context():
        _store().reset()


@bp.get("")
def list_tasks():
    done = request.args.get("done")
    if done is not None and done not in ("true", "false"):
        abort(400, description="done must be 'true' or 'false'")
    wanted = None if done is None else done == "true"
    return jsonify(_store().list(wanted))


@bp.post("")
def create_task():
    payload = request.get_json(silent=True) or {}
    try:
        title = validate_title(payload.get("title"))
    except ValidationError as exc:
        abort(400, description=str(exc))
    return jsonify(_store().create(title)), 201


@bp.get("/<int:task_id>")
def get_task(task_id: int):
    task = _store().get(task_id)
    if task is None:
        _not_found(task_id)
    return jsonify(task)


@bp.patch("/<int:task_id>/complete")
def complete_task(task_id: int):
    task = _store().complete(task_id)
    if task is None:
        _not_found(task_id)
    return jsonify(task)


@bp.delete("/<int:task_id>")
def delete_task(task_id: int):
    if not _store().delete(task_id):
        _not_found(task_id)
    return "", 204
