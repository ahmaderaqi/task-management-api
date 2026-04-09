from http import HTTPStatus

from bson import ObjectId
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import mongo
from app.services.project_service import ProjectService
from app.utils.responses import success_response
from app.utils.serializers import serialize_project
from app.utils.validators import parse_object_id, require_fields

projects_bp = Blueprint("projects", __name__)


@projects_bp.post("")
@jwt_required()
def create_project():
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["name"])

    current_user_id = ObjectId(get_jwt_identity())
    raw_members = payload.get("members", [])
    member_ids = [parse_object_id(member_id, "member id") for member_id in raw_members]

    service = ProjectService(mongo.db)
    project = service.create_project(
        name=payload["name"],
        description=payload.get("description"),
        owner_id=current_user_id,
        member_ids=member_ids,
    )
    return success_response(
        {"project": serialize_project(project)},
        "Project created successfully",
        HTTPStatus.CREATED,
    )


@projects_bp.get("")
@jwt_required()
def list_projects():
    current_user_id = ObjectId(get_jwt_identity())
    service = ProjectService(mongo.db)
    projects = service.list_projects_for_user(current_user_id)
    return success_response({"projects": [serialize_project(project) for project in projects]})


@projects_bp.get("/<project_id>")
@jwt_required()
def get_project(project_id):
    current_user_id = ObjectId(get_jwt_identity())
    service = ProjectService(mongo.db)
    project = service.get_project_for_user(parse_object_id(project_id, "project id"), current_user_id)
    return success_response({"project": serialize_project(project)})


@projects_bp.delete("/<project_id>")
@jwt_required()
def delete_project(project_id):
    current_user_id = ObjectId(get_jwt_identity())
    service = ProjectService(mongo.db)
    service.delete_project(parse_object_id(project_id, "project id"), current_user_id)
    mongo.db.tasks.delete_many({"project_id": parse_object_id(project_id, "project id")})
    return success_response(message="Project deleted successfully", status_code=HTTPStatus.OK)
