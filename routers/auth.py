from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import Usuario
from schemas.usuario import LoginRequest, TokenResponse
from security import crear_access_token, verificar_contraseña


router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/login", response_model=TokenResponse)
async def iniciar_sesión(datos: LoginRequest, db: Session = Depends(get_db)):
    correo_normalizado = str(datos.correo).lower()

    usuario = (
        db.query(Usuario)
        .filter(Usuario.correo == correo_normalizado)
        .first()
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    contraseña_correcta = verificar_contraseña(
        datos.contraseña,
        usuario.contraseña,
    )

    if not contraseña_correcta:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = crear_access_token(
        data={
            "sub": str(usuario.id),
            "correo": usuario.correo,
            "rol_id": str(usuario.rol_id),
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "usuario": usuario,
    }