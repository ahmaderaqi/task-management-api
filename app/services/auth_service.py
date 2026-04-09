from datetime import datetime, timezone
from http import HTTPStatus

from pymongo.errors import DuplicateKeyError

from app.utils.responses import APIError
from app.utils.security import hash_password, verify_password
from app.utils.validators import validate_email_address, validate_password_strength


class AuthService:
    def __init__(self, db):
        self.users = db.users

    def register_user(self, name: str, email: str, password: str):
        email = validate_email_address(email)
        validate_password_strength(password)

        user = {
            "name": name.strip(),
            "email": email,
            "password_hash": hash_password(password),
            "created_at": datetime.now(timezone.utc),
        }
        try:
            result = self.users.insert_one(user)
        except DuplicateKeyError as exc:
            raise APIError("Email already exists", HTTPStatus.BAD_REQUEST) from exc

        user["_id"] = result.inserted_id
        return user

    def authenticate_user(self, email: str, password: str):
        email = validate_email_address(email)
        user = self.users.find_one({"email": email})
        if not user or not verify_password(password, user["password_hash"]):
            raise APIError("Invalid email or password", HTTPStatus.UNAUTHORIZED)
        return user
