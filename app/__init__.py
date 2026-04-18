from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flasgger import Swagger

from config import config_by_name

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()


def create_app(config_name: str = "default") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    Swagger(app, template=_swagger_template())

    # Blueprints
    from app.controllers.alumno_controller import alumno_bp
    from app.controllers.auth_controller import auth_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(alumno_bp, url_prefix="/api/alumnos")

    # Error handlers
    _register_error_handlers(app)

    return app


def _swagger_template() -> dict:
    return {
        "swagger": "2.0",
        "info": {
            "title": "API Gestión de Alumnos",
            "description": "API REST para la gestión de alumnos con autenticación JWT",
            "version": "1.0.0",
        },
        "basePath": "/",
        "securityDefinitions": {
            "Bearer": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "JWT en el header. Formato: **Bearer &lt;token&gt;**",
            }
        },
        "consumes": ["application/json"],
        "produces": ["application/json"],
    }


def _register_error_handlers(app: Flask) -> None:
    from flask import jsonify

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"success": False, "message": "Solicitud incorrecta", "error": str(e)}), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({"success": False, "message": "No autorizado", "error": str(e)}), 401

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"success": False, "message": "Recurso no encontrado", "error": str(e)}), 404

    @app.errorhandler(422)
    def unprocessable(e):
        return jsonify({"success": False, "message": "Datos no procesables", "error": str(e)}), 422

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"success": False, "message": "Error interno del servidor", "error": str(e)}), 500
