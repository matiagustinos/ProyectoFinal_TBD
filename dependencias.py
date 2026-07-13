from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from database import get_db
from models import Usuario
from security import verificar_token


oauth2_schema = OAuth2PasswordBearer(
    tokenUrl="/auth/token"
)


async def obtener_usuario_actual(token: str = Depends(oauth2_schema), db: Session = Depends(get_db)) -> Usuario:
    payload = verificar_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )

    usuario_id = payload.get("sub")

    if usuario_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="El token no contiene un usuario válido",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        usuario_uuid = UUID(usuario_id)

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="El identificador del usuario no es válido",
            headers={"WWW-Authenticate": "Bearer"},
        )

    usuario = (
        db.query(Usuario)
        .filter(Usuario.id == usuario_uuid)
        .first()
    )

    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="El usuario asociado al token no existe",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return usuario


def requerir_roles(*roles_permitidos: str):
    async def verificar_rol(usuario_actual: Usuario = Depends(obtener_usuario_actual)) -> Usuario:
        if usuario_actual.rol is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="El usuario no tiene un rol asignado",
            )

        nombre_rol = usuario_actual.rol.nombre.strip().lower()

        roles_normalizados = {
            rol.strip().lower()
            for rol in roles_permitidos
        }

        if nombre_rol not in roles_normalizados:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permisos para realizar esta acción",
            )

        return usuario_actual

    return verificar_rol