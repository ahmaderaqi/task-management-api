from http import HTTPStatus

from flask import Blueprint, request
from flask_jwt_extended import create_access_token

from app.extensions import mongo
from app.services.auth_service import AuthService
from app.utils.responses import APIError, success_response
from app.utils.serializers import serialize_user
from app.utils.validators import require_fields

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["name", "email", "password"])

    service = AuthService(mongo.db)
    user = service.register_user(payload["name"], payload["email"], payload["password"])
    return success_response(
        {"user": serialize_user(user)},
        "User registered successfully",
        HTTPStatus.CREATED,
    )


@auth_bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}
    require_fields(payload, ["email", "password"])

    service = AuthService(mongo.db)
    user = service.authenticate_user(payload["email"], payload["password"])
    token = create_access_token(identity=str(user["_id"]))

    return success_response(
        {"token": token, "user": serialize_user(user)},
        "Login successful",
        HTTPStatus.OK,
    )
