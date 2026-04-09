from datetime import datetime, timezone
from http import HTTPStatus

from bson import ObjectId

from app.utils.responses import APIError


class TaskService:
    def __init__(self, db):
        self.tasks = db.tasks
        self.projects = db.projects
        self.users = db.users

    def create_task(self, payload: dict, current_user_id: ObjectId):
        project = self.projects.find_one({"_id": payload["project_id"], "members": current_user_id})
        if not project:
            raise APIError("Project not found or access denied", HTTPStatus.NOT_FOUND)

        assignee = payload.get("assignee")
        if assignee:
            self._ensure_user_is_project_member(assignee, project)

        task = {
            "title": payload["title"].strip(),
            "description": payload.get("description"),
            "status": payload.get("status", "todo"),
            "due_date": payload.get("due_date"),
            "project_id": payload["project_id"],
            "assignee": assignee,
            "created_by": current_user_id,
            "created_at": datetime.now(timezone.utc),
            "updated_at": None,
        }
        result = self.tasks.insert_one(task)
        task["_id"] = result.inserted_id
        return task

    def get_task_for_user(self, task_id: ObjectId, current_user_id: ObjectId):
        task = self.tasks.find_one({"_id": task_id})
        if not task:
            raise APIError("Task not found", HTTPStatus.NOT_FOUND)

        self._ensure_project_access(task["project_id"], current_user_id)
        return task

    def update_task(self, task_id: ObjectId, updates: dict, current_user_id: ObjectId):
        task = self.tasks.find_one({"_id": task_id})
        if not task:
            raise APIError("Task not found", HTTPStatus.NOT_FOUND)

        project = self._ensure_project_access(task["project_id"], current_user_id)

        if "assignee" in updates and updates["assignee"] is not None:
            self._ensure_user_is_project_member(updates["assignee"], project)

        updates["updated_at"] = datetime.now(timezone.utc)
        self.tasks.update_one({"_id": task_id}, {"$set": updates})
        return self.tasks.find_one({"_id": task_id})

    def delete_task(self, task_id: ObjectId, current_user_id: ObjectId):
        task = self.tasks.find_one({"_id": task_id})
        if not task:
            raise APIError("Task not found", HTTPStatus.NOT_FOUND)

        self._ensure_project_access(task["project_id"], current_user_id)
        self.tasks.delete_one({"_id": task_id})

    def filter_tasks(self, filters: dict, current_user_id: ObjectId, page: int, limit: int):
        accessible_project_ids = [
            project["_id"] for project in self.projects.find({"members": current_user_id}, {"_id": 1})
        ]
        query = {"project_id": {"$in": accessible_project_ids}}

        for key, value in filters.items():
            if value is not None:
                query[key] = value

        cursor = self.tasks.find(query).sort("created_at", -1).skip((page - 1) * limit).limit(limit)
        total = self.tasks.count_documents(query)
        return list(cursor), total

    def _ensure_project_access(self, project_id: ObjectId, current_user_id: ObjectId):
        project = self.projects.find_one({"_id": project_id, "members": current_user_id})
        if not project:
            raise APIError("Project not found or access denied", HTTPStatus.NOT_FOUND)
        return project

    def _ensure_user_is_project_member(self, user_id: ObjectId, project: dict):
        user_exists = self.users.count_documents({"_id": user_id}, limit=1)
        if not user_exists:
            raise APIError("Assignee does not exist", HTTPStatus.BAD_REQUEST)
        if user_id not in project.get("members", []):
            raise APIError("Assignee must be a member of the project", HTTPStatus.BAD_REQUEST)
