from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

from app.services.auth_service import AuthService

auth_bp = Blueprint("auth", __name__)
_service = AuthService()


def _ok(data, message="OK", status=200):
    return jsonify({"success": True, "message": message, "data": data}), status


def _err(message, status=400):
    return jsonify({"success": False, "message": message, "data": None}), status


# ── POST /api/auth/login ──────────────────────────────────────────────────────
@auth_bp.post("/login")
def login():
    """
    Autenticación de usuario
    ---
    tags:
      - Autenticación
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - username
            - password
          properties:
            username:
              type: string
              example: admin
            password:
              type: string
              example: admin123
    responses:
      200:
        description: Login exitoso, retorna token JWT
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            message:
              type: string
              example: Login exitoso
            data:
              type: object
              properties:
                access_token:
                  type: string
                  example: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
                token_type:
                  type: string
                  example: Bearer
                usuario:
                  type: object
                  properties:
                    id:
                      type: integer
                    username:
                      type: string
      400:
        description: Datos faltantes
      401:
        description: Credenciales inválidas
    """
    data = request.get_json(silent=True)
    if not data:
        return _err("El cuerpo de la solicitud debe ser JSON válido.")

    username = data.get("username", "").strip()
    password = data.get("password", "")

    result, error = _service.login(username, password)
    if error:
        return _err(error, 401)

    return _ok(result, "Login exitoso.")


# ── GET /api/auth/me ──────────────────────────────────────────────────────────
@auth_bp.get("/me")
@jwt_required()
def me():
    """
    Obtener información del usuario autenticado
    ---
    tags:
      - Autenticación
    security:
      - Bearer: []
    responses:
      200:
        description: Información del usuario actual
      401:
        description: Token inválido o expirado
    """
    user_id = get_jwt_identity()
    claims = get_jwt()
    return _ok(
        {"id": user_id, "username": claims.get("username")},
        "Usuario autenticado.",
    )
