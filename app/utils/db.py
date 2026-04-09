from pymongo import ASCENDING, DESCENDING


def ensure_indexes(db):
    db.users.create_index([("email", ASCENDING)], unique=True, name="uniq_user_email")
    db.projects.create_index([("owner", ASCENDING)], name="project_owner_idx")
    db.projects.create_index([("members", ASCENDING)], name="project_members_idx")
    db.projects.create_index([("created_at", DESCENDING)], name="project_created_at_idx")

    db.tasks.create_index([("project_id", ASCENDING)], name="task_project_idx")
    db.tasks.create_index([("assignee", ASCENDING)], name="task_assignee_idx")
    db.tasks.create_index([("status", ASCENDING)], name="task_status_idx")
    db.tasks.create_index([("due_date", ASCENDING)], name="task_due_date_idx")
    db.tasks.create_index(
        [("project_id", ASCENDING), ("status", ASCENDING), ("assignee", ASCENDING)],
        name="task_filter_compound_idx",
    )
