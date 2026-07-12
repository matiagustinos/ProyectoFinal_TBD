from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from pwdlib import PasswordHash

from config import settings

pwd_context = PasswordHash.recommended()

def encriptar_contraseña(contraseña: str) -> str:
    return pwd_context.hash(contraseña)


def verificar_contraseña(contraseña_plana: str, contraseña_encriptada: str) -> bool:
    return pwd_context.verify(contraseña_plana, contraseña_encriptada)


def crear_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    datos_codificar = data.copy()

    if expires_delta:
        expiracion = datetime.now(timezone.utc) + expires_delta
    else:
        expiracion = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTOS)

    datos_codificar.update({"exp": expiracion})

    return jwt.encode(
        datos_codificar,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )


def verificar_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        return payload

    except jwt.InvalidTokenError:
        return None