from http import HTTPStatus

from bson import ObjectId
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import mongo
from app.services.task_service import TaskService
from app.utils.responses import success_response
from app.utils.serializers import serialize_task
from app.utils.validators import (
    parse_iso_datetime,
    parse_object_id,
    parse_optional_object_id,
    require_fields,
    validate_task_status,
)

tasks_bp = Blueprint("tasks", __name__)


@tasks_bp.post("")
@jwt_required()
def create_task():
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["title", "project_id"])
    validate_task_status(payload.get("status", "todo"))

    current_user_id = ObjectId(get_jwt_identity())
    parsed_payload = {
        "title": payload["title"],
        "description": payload.get("description"),
        "status": payload.get("status", "todo"),
        "due_date": parse_iso_datetime(payload.get("due_date"), "due_date"),
        "project_id": parse_object_id(payload["project_id"], "project_id"),
        "assignee": parse_optional_object_id(payload.get("assignee"), "assignee"),
    }

    service = TaskService(mongo.db)
    task = service.create_task(parsed_payload, current_user_id)
    return success_response({"task": serialize_task(task)}, "Task created successfully", HTTPStatus.CREATED)


@tasks_bp.get("/<task_id>")
@jwt_required()
def get_task(task_id):
    current_user_id = ObjectId(get_jwt_identity())
    service = TaskService(mongo.db)
    task = service.get_task_for_user(parse_object_id(task_id, "task id"), current_user_id)
    return success_response({"task": serialize_task(task)})


@tasks_bp.put("/<task_id>")
@jwt_required()
def update_task(task_id):
    payload = request.get_json(silent=True) or {}
    updates = {}

    if "title" in payload:
        updates["title"] = payload["title"].strip()
    if "description" in payload:
        updates["description"] = payload.get("description")
    if "status" in payload:
        validate_task_status(payload["status"])
        updates["status"] = payload["status"]
    if "due_date" in payload:
        updates["due_date"] = parse_iso_datetime(payload.get("due_date"), "due_date")
    if "assignee" in payload:
        updates["assignee"] = parse_optional_object_id(payload.get("assignee"), "assignee")

    current_user_id = ObjectId(get_jwt_identity())
    service = TaskService(mongo.db)
    task = service.update_task(parse_object_id(task_id, "task id"), updates, current_user_id)
    return success_response({"task": serialize_task(task)}, "Task updated successfully")


@tasks_bp.delete("/<task_id>")
@jwt_required()
def delete_task(task_id):
    current_user_id = ObjectId(get_jwt_identity())
    service = TaskService(mongo.db)
    service.delete_task(parse_object_id(task_id, "task id"), current_user_id)
    return success_response(message="Task deleted successfully")


@tasks_bp.get("")
@jwt_required()
def list_or_filter_tasks():
    current_user_id = ObjectId(get_jwt_identity())

    status = request.args.get("status")
    assignee = request.args.get("assignee")
    due_date = request.args.get("due_date")
    project_id = request.args.get("project_id")
    page = max(int(request.args.get("page", 1)), 1)
    limit = min(max(int(request.args.get("limit", 10)), 1), 100)

    validate_task_status(status) if status else None
    filters = {
        "status": status,
        "assignee": parse_optional_object_id(assignee, "assignee") if assignee else None,
        "due_date": parse_iso_datetime(due_date, "due_date") if due_date else None,
        "project_id": parse_optional_object_id(project_id, "project_id") if project_id else None,
    }

    service = TaskService(mongo.db)
    tasks, total = service.filter_tasks(filters, current_user_id, page, limit)

    return success_response(
        {
            "tasks": [serialize_task(task) for task in tasks],
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit,
            },
        }
    )
