from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required

from app.services.alumno_service import AlumnoService

alumno_bp = Blueprint("alumnos", __name__)
_service = AlumnoService()


def _ok(data, message="OK", status=200):
    return jsonify({"success": True, "message": message, "data": data}), status


def _err(message, status=400):
    return jsonify({"success": False, "message": message, "data": None}), status


# ── GET /api/alumnos ──────────────────────────────────────────────────────────
@alumno_bp.get("/")
@jwt_required()
def get_all():
    """
    Obtener todos los alumnos
    ---
    tags:
      - Alumnos
    security:
      - Bearer: []
    responses:
      200:
        description: Lista de alumnos obtenida correctamente
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            message:
              type: string
              example: OK
            data:
              type: array
              items:
                $ref: '#/definitions/Alumno'
      401:
        description: Token inválido o no proporcionado
    definitions:
      Alumno:
        type: object
        properties:
          id:
            type: integer
            example: 1
          nombre:
            type: string
            example: Juan
          apellido_paterno:
            type: string
            example: García
          apellido_materno:
            type: string
            example: López
          nombre_completo:
            type: string
            example: Juan García López
          matricula:
            type: string
            example: A12345
          correo:
            type: string
            example: juan.garcia@escuela.edu.mx
          fecha_alta:
            type: string
            example: "2026-03-21 10:30:00"
          activo:
            type: boolean
            example: true
    """
    alumnos = _service.get_all()
    return _ok(alumnos, f"{len(alumnos)} alumno(s) encontrado(s)")


# ── GET /api/alumnos/<id> ─────────────────────────────────────────────────────
@alumno_bp.get("/<int:alumno_id>")
@jwt_required()
def get_by_id(alumno_id: int):
    """
    Obtener un alumno por ID
    ---
    tags:
      - Alumnos
    security:
      - Bearer: []
    parameters:
      - name: alumno_id
        in: path
        type: integer
        required: true
        description: ID del alumno
    responses:
      200:
        description: Alumno encontrado
        schema:
          $ref: '#/definitions/RespuestaAlumno'
      404:
        description: Alumno no encontrado
    definitions:
      RespuestaAlumno:
        type: object
        properties:
          success:
            type: boolean
          message:
            type: string
          data:
            $ref: '#/definitions/Alumno'
    """
    alumno, error = _service.get_by_id(alumno_id)
    if error:
        return _err(error, 404)
    return _ok(alumno)


# ── POST /api/alumnos ─────────────────────────────────────────────────────────
@alumno_bp.post("/")
@jwt_required()
def create():
    """
    Crear un nuevo alumno
    ---
    tags:
      - Alumnos
    security:
      - Bearer: []
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - nombre
            - apellido_paterno
            - apellido_materno
            - matricula
            - correo
          properties:
            nombre:
              type: string
              example: Juan
            apellido_paterno:
              type: string
              example: García
            apellido_materno:
              type: string
              example: López
            matricula:
              type: string
              example: A12345
            correo:
              type: string
              example: juan.garcia@escuela.edu.mx
    responses:
      201:
        description: Alumno creado exitosamente
      400:
        description: Datos inválidos o duplicados
    """
    data = request.get_json(silent=True)
    if not data:
        return _err("El cuerpo de la solicitud debe ser JSON válido.")
    alumno, error = _service.create(data)
    if error:
        return _err(error, 400)
    return _ok(alumno, "Alumno creado exitosamente.", 201)


# ── PUT /api/alumnos/<id> ─────────────────────────────────────────────────────
@alumno_bp.put("/<int:alumno_id>")
@jwt_required()
def update(alumno_id: int):
    """
    Actualizar un alumno
    ---
    tags:
      - Alumnos
    security:
      - Bearer: []
    parameters:
      - name: alumno_id
        in: path
        type: integer
        required: true
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            nombre:
              type: string
              example: Juan
            apellido_paterno:
              type: string
              example: García
            apellido_materno:
              type: string
              example: López
            correo:
              type: string
              example: juan.garcia@escuela.edu.mx
    responses:
      200:
        description: Alumno actualizado correctamente
      400:
        description: Datos inválidos
      404:
        description: Alumno no encontrado
    """
    data = request.get_json(silent=True)
    if not data:
        return _err("El cuerpo de la solicitud debe ser JSON válido.")
    alumno, error = _service.update(alumno_id, data)
    if error:
        status = 404 if "no encontrado" in error else 400
        return _err(error, status)
    return _ok(alumno, "Alumno actualizado correctamente.")


# ── DELETE /api/alumnos/<id> ──────────────────────────────────────────────────
@alumno_bp.delete("/<int:alumno_id>")
@jwt_required()
def delete(alumno_id: int):
    """
    Eliminar un alumno (soft delete)
    ---
    tags:
      - Alumnos
    security:
      - Bearer: []
    parameters:
      - name: alumno_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Alumno eliminado correctamente
      404:
        description: Alumno no encontrado
    """
    success, error = _service.delete(alumno_id)
    if not success:
        return _err(error, 404)
    return _ok(None, f"Alumno con id '{alumno_id}' eliminado correctamente.")


# ── GET /api/alumnos/rango-fecha ──────────────────────────────────────────────
@alumno_bp.get("/rango-fecha")
@jwt_required()
def get_by_rango_fecha():
    """
    Consultar alumnos por rango de fecha de alta
    ---
    tags:
      - Alumnos
    security:
      - Bearer: []
    parameters:
      - name: fecha_inicio
        in: query
        type: string
        required: true
        description: "Fecha de inicio (YYYY-MM-DD)"
        example: "2026-03-01"
      - name: fecha_fin
        in: query
        type: string
        required: true
        description: "Fecha de fin (YYYY-MM-DD)"
        example: "2026-03-31"
    responses:
      200:
        description: Alumnos encontrados en el rango de fechas
      400:
        description: Parámetros de fecha inválidos
    """
    fecha_inicio = request.args.get("fecha_inicio")
    fecha_fin = request.args.get("fecha_fin")
    alumnos, error = _service.get_by_fecha_rango(fecha_inicio, fecha_fin)
    if error:
        return _err(error, 400)
    return _ok(alumnos, f"{len(alumnos)} alumno(s) encontrado(s) en el rango.")
