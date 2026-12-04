"""In-memory task store and REST endpoints (SQLite/PostgreSQL come in later TPs)."""

from itertools import count

from flask import Blueprint, abort, jsonify, request

from app.services import ValidationError, validate_title

bp = Blueprint("tasks", __name__, url_prefix="/tasks")
_tasks: dict[int, dict] = {}
_ids = count(1)


def reset_store() -> None:
    """Empty the store and restart ids (used by the test suite)."""
    global _ids
    _tasks.clear()
    _ids = count(1)


def _get_task_or_404(task_id: int) -> dict:
    task = _tasks.get(task_id)
    if task is None:
        abort(404, description=f"task {task_id} not found")
    return task


@bp.get("")
def list_tasks():
    tasks = list(_tasks.values())
    done = request.args.get("done")
    if done is not None:
        if done not in ("true", "false"):
            abort(400, description="done must be 'true' or 'false'")
        wanted = done == "true"
        tasks = [t for t in tasks if t["done"] is wanted]
    return jsonify(tasks)


@bp.post("")
def create_task():
    payload = request.get_json(silent=True) or {}
    try:
        title = validate_title(payload.get("title"))
    except ValidationError as exc:
        abort(400, description=str(exc))
    task = {"id": next(_ids), "title": title, "done": False}
    _tasks[task["id"]] = task
    return jsonify(task), 201


@bp.patch("/<int:task_id>/complete")
def complete_task(task_id: int):
    task = _get_task_or_404(task_id)
    task["done"] = True
    return jsonify(task)


@bp.delete("/<int:task_id>")
def delete_task(task_id: int):
    if _tasks.pop(task_id, None) is None:
        abort(404, description=f"task {task_id} not found")
    return "", 204


@bp.get("/<int:task_id>")
def get_task(task_id: int):
    return jsonify(_get_task_or_404(task_id))


def _normalise(title: str) -> str:
    """Collapse whitespace, drop control characters and cap the length."""
    cleaned = []
    previous_space = False
    for char in title:
        if char in "\t\r\n":
            char = " "
        if not char.isprintable():
            continue
        if char == " ":
            if previous_space:
                continue
            previous_space = True
        else:
            previous_space = False
        cleaned.append(char)
    result = "".join(cleaned).strip()
    if len(result) > 120:
        result = result[:120].rstrip()
    if result.isupper():
        result = result.capitalize()
    return result
