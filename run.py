import sys
import os
from sqlalchemy import create_engine, text

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask
from flasgger import Swagger
from config import Config
from extensions import db, migrate, jwt

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": "apispec_1",
                "route": "/apispec_1.json",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/docs"
    }

    template = {
        "swagger": "2.0",
        "info": {
            "title": "Backend Control Escolar",
            "version": "2.0.0",
            "description": "API REST con JWT y MySQL"
        },
        "securityDefinitions": {
            "Bearer": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "Escribe: Bearer [tu_token]"
            }
        }
    }

    Swagger(app, config=swagger_config, template=template)

    from controllers.acceso_sistema import auth_bp
    from controllers.gestion_estudiantes import alumno_bp

    app.register_blueprint(auth_bp,   url_prefix="/api/v1/auth")
    app.register_blueprint(alumno_bp, url_prefix="/api/v1/students")

    return app

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        try:
            uri = f"mysql+pymysql://{app.config['DB_USER']}:{app.config['DB_PASSWORD']}@{app.config['DB_HOST']}:{app.config['DB_PORT']}/"
            engine = create_engine(uri)
            with engine.connect() as conn:
                conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {app.config['DB_NAME']}"))
                conn.execute(text("commit"))
            db.create_all()
            print("✔️ Tablas sincronizadas en MySQL.")

            from repositories.usuario_db import UsuarioRepository
            repo = UsuarioRepository()
            if not repo.exists("admin_luz"):
                repo.create("admin_luz", "pass_luz_2026")
                print("🚀 Usuario creado: admin_luz / pass_luz_2026")
        except Exception as e:
            print(f"❌ Error: {e}")

    app.run(host="0.0.0.0", port=5000, debug=True)