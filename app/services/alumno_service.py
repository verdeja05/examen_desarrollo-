import re
from datetime import datetime, timedelta, timezone
from typing import Optional

from app.repositories.alumno_repository import AlumnoRepository
from app.models.alumno_model import Alumno


class AlumnoService:
    """Lógica de negocio para Alumnos."""

    def __init__(self):
        self.repo = AlumnoRepository()

    # ── Validaciones ──────────────────────────────────────────────────────────

    def _validate_correo(self, correo: str) -> bool:
        pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
        return bool(re.match(pattern, correo))

    def _validate_required_fields(self, data: dict, fields: list[str]) -> Optional[str]:
        for field in fields:
            if not data.get(field) or not str(data[field]).strip():
                return f"El campo '{field}' es obligatorio y no puede estar vacío."
        return None

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def get_all(self) -> list[dict]:
        alumnos = self.repo.get_all()
        return [a.to_dict() for a in alumnos]

    def get_by_id(self, alumno_id: int) -> tuple[Optional[dict], Optional[str]]:
        alumno = self.repo.get_by_id(alumno_id)
        if not alumno:
            return None, f"Alumno con id '{alumno_id}' no encontrado."
        return alumno.to_dict(), None

    def create(self, data: dict) -> tuple[Optional[dict], Optional[str]]:
        required = ["nombre", "apellido_paterno", "apellido_materno", "matricula", "correo"]
        error = self._validate_required_fields(data, required)
        if error:
            return None, error

        correo = data["correo"].strip().lower()
        if not self._validate_correo(correo):
            return None, "El formato del correo electrónico no es válido."

        if self.repo.get_by_matricula(data["matricula"].strip().upper()):
            return None, f"La matrícula '{data['matricula']}' ya está registrada."

        if self.repo.get_by_correo(correo):
            return None, f"El correo '{correo}' ya está registrado."

        alumno = self.repo.create(data)
        return alumno.to_dict(), None

    def update(self, alumno_id: int, data: dict) -> tuple[Optional[dict], Optional[str]]:
        alumno = self.repo.get_by_id(alumno_id)
        if not alumno:
            return None, f"Alumno con id '{alumno_id}' no encontrado."

        if "correo" in data and data["correo"]:
            correo = data["correo"].strip().lower()
            if not self._validate_correo(correo):
                return None, "El formato del correo electrónico no es válido."
            existing = self.repo.get_by_correo(correo)
            if existing and existing.id != alumno_id:
                return None, f"El correo '{correo}' ya está registrado por otro alumno."
            data["correo"] = correo

        alumno_actualizado = self.repo.update(alumno, data)
        return alumno_actualizado.to_dict(), None

    def delete(self, alumno_id: int) -> tuple[bool, Optional[str]]:
        alumno = self.repo.get_by_id(alumno_id)
        if not alumno:
            return False, f"Alumno con id '{alumno_id}' no encontrado."
        self.repo.delete(alumno)
        return True, None

    # ── Consulta por rango de fecha ───────────────────────────────────────────

    def get_by_fecha_rango(
        self, fecha_inicio_str: str, fecha_fin_str: str
    ) -> tuple[Optional[list[dict]], Optional[str]]:
        if not fecha_inicio_str or not fecha_fin_str:
            return None, "Se requieren 'fecha_inicio' y 'fecha_fin' (formato: YYYY-MM-DD)."

        try:
            fecha_inicio = datetime.strptime(fecha_inicio_str, "%Y-%m-%d").replace(
                tzinfo=timezone.utc
            )
            # Incluir todo el día de fecha_fin
            fecha_fin = datetime.strptime(fecha_fin_str, "%Y-%m-%d").replace(
                tzinfo=timezone.utc
            ) + timedelta(days=1) - timedelta(seconds=1)
        except ValueError:
            return None, "Formato de fecha inválido. Use YYYY-MM-DD."

        if fecha_inicio > fecha_fin:
            return None, "La fecha de inicio no puede ser mayor que la fecha fin."

        alumnos = self.repo.get_by_fecha_rango(fecha_inicio, fecha_fin)
        return [a.to_dict() for a in alumnos], None
