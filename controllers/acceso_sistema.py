from flask import Blueprint, request, jsonify
from services.auth_service import AuthService

auth_bp = Blueprint("auth", __name__)
svc = AuthService()

@auth_bp.post("/login")
def login():
    """
    Login - Genera Token JWT
    ---
    tags:
      - Autenticacion
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required: [usuario, contrasena]
          properties:
            usuario:
              type: string
              example: admin_luz
            contrasena:
              type: string
              example: pass_luz_2026
    responses:
      200:
        description: Token generado
      401:
        description: Credenciales invalidas
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"success": False, "message": "Body JSON requerido"}), 400

    result, error = svc.login(
        data.get("usuario", ""),
        data.get("contrasena", "")
    )
    if error:
        return jsonify({"success": False, "message": error}), 401
    return jsonify({"success": True, "data": result}), 200