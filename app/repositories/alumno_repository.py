from datetime import datetime
from typing import Optional

from app import db
from app.models.alumno_model import Alumno


class AlumnoRepository:
    """Acceso a datos para la entidad Alumno."""

    def get_all(self) -> list[Alumno]:
        return Alumno.query.filter_by(activo=True).order_by(Alumno.fecha_alta.desc()).all()

    def get_by_id(self, alumno_id: int) -> Optional[Alumno]:
        return Alumno.query.filter_by(id=alumno_id, activo=True).first()

    def get_by_matricula(self, matricula: str) -> Optional[Alumno]:
        return Alumno.query.filter_by(matricula=matricula).first()

    def get_by_correo(self, correo: str) -> Optional[Alumno]:
        return Alumno.query.filter_by(correo=correo).first()

    def get_by_fecha_rango(self, fecha_inicio: datetime, fecha_fin: datetime) -> list[Alumno]:
        return (
            Alumno.query.filter(
                Alumno.fecha_alta >= fecha_inicio,
                Alumno.fecha_alta <= fecha_fin,
                Alumno.activo == True,
            )
            .order_by(Alumno.fecha_alta.asc())
            .all()
        )

    def create(self, data: dict) -> Alumno:
        alumno = Alumno(
            nombre=data["nombre"].strip(),
            apellido_paterno=data["apellido_paterno"].strip(),
            apellido_materno=data["apellido_materno"].strip(),
            matricula=data["matricula"].strip().upper(),
            correo=data["correo"].strip().lower(),
        )
        db.session.add(alumno)
        db.session.commit()
        db.session.refresh(alumno)
        return alumno

    def update(self, alumno: Alumno, data: dict) -> Alumno:
        updatable = ["nombre", "apellido_paterno", "apellido_materno", "correo"]
        for field in updatable:
            if field in data and data[field] is not None:
                value = data[field].strip()
                if field == "correo":
                    value = value.lower()
                setattr(alumno, field, value)
        db.session.commit()
        db.session.refresh(alumno)
        return alumno

    def delete(self, alumno: Alumno) -> None:
        """Soft delete."""
        alumno.activo = False
        db.session.commit()

    def hard_delete(self, alumno: Alumno) -> None:
        db.session.delete(alumno)
        db.session.commit()
