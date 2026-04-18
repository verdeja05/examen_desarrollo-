from typing import Optional

from app import db
from app.models.usuario_model import Usuario


class UsuarioRepository:
    """Acceso a datos para la entidad Usuario."""

    def get_by_username(self, username: str) -> Optional[Usuario]:
        return Usuario.query.filter_by(username=username, activo=True).first()

    def get_by_id(self, user_id: int) -> Optional[Usuario]:
        return Usuario.query.filter_by(id=user_id, activo=True).first()

    def create(self, username: str, password: str) -> Usuario:
        usuario = Usuario(username=username)
        usuario.set_password(password)
        db.session.add(usuario)
        db.session.commit()
        db.session.refresh(usuario)
        return usuario

    def exists(self, username: str) -> bool:
        return Usuario.query.filter_by(username=username).first() is not None
