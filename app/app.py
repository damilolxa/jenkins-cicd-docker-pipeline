"""Small to-do API that the Jenkins pipeline tests, packages, and ships."""
import os

from flask import Flask, abort, jsonify, request

app = Flask(__name__)

_tasks = {}
_next_id = 1


@app.get("/")
def home():
    return jsonify(app="todo-api", version=os.environ.get("APP_VERSION", "dev"))


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/tasks")
def list_tasks():
    return jsonify(list(_tasks.values()))


@app.post("/tasks")
def create_task():
    global _next_id
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title:
        abort(400, description="title is required")
    task = {"id": _next_id, "title": title, "done": False}
    _tasks[_next_id] = task
    _next_id += 1
    return jsonify(task), 201


@app.patch("/tasks/<int:task_id>")
def complete_task(task_id):
    task = _tasks.get(task_id)
    if task is None:
        abort(404)
    task["done"] = True
    return jsonify(task)


@app.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    if _tasks.pop(task_id, None) is None:
        abort(404)
    return "", 204


def reset():
    """Clear all tasks (used by tests)."""
    global _next_id
    _tasks.clear()
    _next_id = 1


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
