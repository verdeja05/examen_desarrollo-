import re
from datetime import datetime, timedelta
from repositories.alumno_repository import AlumnoRepository

class AlumnoService:
    def __init__(self):
        self.repo = AlumnoRepository()

    def _correo_valido(self, correo):
        return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", correo))

    def get_all(self):
        return [a.to_dict() for a in self.repo.get_all()]

    def get_by_id(self, alumno_id):
        alumno = self.repo.get_by_id(alumno_id)
        if not alumno:
            return None, f"Alumno {alumno_id} no encontrado."
        return alumno.to_dict(), None

    def create(self, data):
        if not data:
            return None, "Body JSON requerido."
        for field in ["nombre", "apellido_paterno", "apellido_materno", "matricula", "correo"]:
            if not data.get(field, "").strip():
                return None, f"El campo '{field}' es obligatorio."
        if not self._correo_valido(data["correo"]):
            return None, "Formato de correo invalido."
        if self.repo.get_by_matricula(data["matricula"].strip().upper()):
            return None, f"La matricula '{data['matricula']}' ya existe."
        if self.repo.get_by_correo(data["correo"].strip().lower()):
            return None, f"El correo '{data['correo']}' ya existe."
        alumno = self.repo.create(data)
        return alumno.to_dict(), None

    def update(self, alumno_id, data):
        alumno = self.repo.get_by_id(alumno_id)
        if not alumno:
            return None, f"Alumno {alumno_id} no encontrado."
        if "correo" in data and data["correo"]:
            if not self._correo_valido(data["correo"]):
                return None, "Formato de correo invalido."
            existente = self.repo.get_by_correo(data["correo"].strip().lower())
            if existente and existente.id != alumno_id:
                return None, "El correo ya pertenece a otro alumno."
        return self.repo.update(alumno, data).to_dict(), None

    def delete(self, alumno_id):
        alumno = self.repo.get_by_id(alumno_id)
        if not alumno:
            return False, f"Alumno {alumno_id} no encontrado."
        self.repo.delete(alumno)
        return True, None

    def get_by_rango_fecha(self, fecha_inicio_str, fecha_fin_str):
        if not fecha_inicio_str or not fecha_fin_str:
            return None, "Se requieren fecha_inicio y fecha_fin (YYYY-MM-DD)."
        try:
            fecha_inicio = datetime.strptime(fecha_inicio_str, "%Y-%m-%d")
            fecha_fin    = datetime.strptime(fecha_fin_str, "%Y-%m-%d") + timedelta(hours=23, minutes=59, seconds=59)
        except ValueError:
            return None, "Formato invalido. Use YYYY-MM-DD."
        if fecha_inicio > fecha_fin:
            return None, "fecha_inicio no puede ser mayor que fecha_fin."
        alumnos = self.repo.get_by_rango_fecha(fecha_inicio, fecha_fin)
        return [a.to_dict() for a in alumnos], None