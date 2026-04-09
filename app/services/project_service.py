from datetime import datetime, timezone
from http import HTTPStatus

from bson import ObjectId

from app.utils.responses import APIError


class ProjectService:
    def __init__(self, db):
        self.projects = db.projects
        self.users = db.users

    def create_project(self, name: str, description: str | None, owner_id: ObjectId, member_ids: list[ObjectId]):
        all_member_ids = list({owner_id, *member_ids})
        self._ensure_users_exist(all_member_ids)

        project = {
            "name": name.strip(),
            "description": description.strip() if description else None,
            "owner": owner_id,
            "members": all_member_ids,
            "created_at": datetime.now(timezone.utc),
        }
        result = self.projects.insert_one(project)
        project["_id"] = result.inserted_id
        return project

    def list_projects_for_user(self, user_id: ObjectId):
        return list(self.projects.find({"members": user_id}).sort("created_at", -1))

    def get_project_for_user(self, project_id: ObjectId, user_id: ObjectId):
        project = self.projects.find_one({"_id": project_id, "members": user_id})
        if not project:
            raise APIError("Project not found", HTTPStatus.NOT_FOUND)
        return project

    def delete_project(self, project_id: ObjectId, user_id: ObjectId):
        result = self.projects.delete_one({"_id": project_id, "owner": user_id})
        if result.deleted_count == 0:
            raise APIError("Project not found or you are not the owner", HTTPStatus.NOT_FOUND)

    def _ensure_users_exist(self, user_ids: list[ObjectId]):
        count = self.users.count_documents({"_id": {"$in": user_ids}})
        if count != len(user_ids):
            raise APIError("One or more project members do not exist", HTTPStatus.BAD_REQUEST)
