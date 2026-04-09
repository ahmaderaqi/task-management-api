
def serialize_user(user: dict) -> dict:
    return {
        "id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"],
        "created_at": user["created_at"].isoformat(),
    }


def serialize_project(project: dict) -> dict:
    return {
        "id": str(project["_id"]),
        "name": project["name"],
        "description": project.get("description"),
        "owner": str(project["owner"]),
        "members": [str(member) for member in project.get("members", [])],
        "created_at": project["created_at"].isoformat(),
    }


def serialize_task(task: dict) -> dict:
    return {
        "id": str(task["_id"]),
        "title": task["title"],
        "description": task.get("description"),
        "status": task["status"],
        "due_date": task["due_date"].isoformat() if task.get("due_date") else None,
        "project_id": str(task["project_id"]),
        "assignee": str(task["assignee"]) if task.get("assignee") else None,
        "created_by": str(task["created_by"]),
        "created_at": task["created_at"].isoformat(),
        "updated_at": task.get("updated_at").isoformat() if task.get("updated_at") else None,
    }
