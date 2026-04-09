from flask import Flask

from .config import Config
from .extensions import jwt, mongo
from .routes.auth import auth_bp
from .routes.health import health_bp
from .routes.projects import projects_bp
from .routes.tasks import tasks_bp
from .utils.db import ensure_indexes
from .utils.responses import register_error_handlers


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    mongo.init_app(app)
    jwt.init_app(app)

    @jwt.unauthorized_loader
    def unauthorized_callback(_error):
        return {"success": False, "message": "Missing or invalid authorization header"}, 401

    @jwt.invalid_token_loader
    def invalid_token_callback(_error):
        return {"success": False, "message": "Invalid token"}, 401

    @jwt.expired_token_loader
    def expired_token_callback(_jwt_header, _jwt_payload):
        return {"success": False, "message": "Token has expired"}, 401

    register_error_handlers(app)

    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(projects_bp, url_prefix="/api/projects")
    app.register_blueprint(tasks_bp, url_prefix="/api/tasks")

    with app.app_context():
        ensure_indexes(mongo.db)

    return app
