from datetime import datetime
from http import HTTPStatus

from bson import ObjectId
from email_validator import EmailNotValidError, validate_email

from .responses import APIError

ALLOWED_TASK_STATUSES = {"todo", "in_progress", "done"}


def require_fields(payload, fields):
    missing = [field for field in fields if not payload.get(field)]
    if missing:
        raise APIError(f"Missing required fields: {', '.join(missing)}", HTTPStatus.BAD_REQUEST)


def validate_email_address(email: str) -> str:
    try:
        return validate_email(email, check_deliverability=False).normalized
    except EmailNotValidError as exc:
        raise APIError(str(exc), HTTPStatus.BAD_REQUEST) from exc


def validate_password_strength(password: str):
    if len(password) < 6:
        raise APIError("Password must be at least 6 characters long", HTTPStatus.BAD_REQUEST)


def parse_object_id(value: str, field_name: str = "id") -> ObjectId:
    if not ObjectId.is_valid(value):
        raise APIError(f"Invalid {field_name}", HTTPStatus.BAD_REQUEST)
    return ObjectId(value)


def parse_optional_object_id(value: str | None, field_name: str):
    if value is None:
        return None
    return parse_object_id(value, field_name)


def parse_iso_datetime(value: str | None, field_name: str):
    if value is None:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise APIError(f"Invalid {field_name}. Expected ISO datetime format.", HTTPStatus.BAD_REQUEST) from exc


def validate_task_status(status: str | None):
    if status is None:
        return
    if status not in ALLOWED_TASK_STATUSES:
        raise APIError(
            f"Invalid status. Allowed values: {', '.join(sorted(ALLOWED_TASK_STATUSES))}",
            HTTPStatus.BAD_REQUEST,
        )
