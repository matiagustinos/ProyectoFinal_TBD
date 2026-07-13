from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import get_db
from models import Usuario
from schemas.usuario import LoginRequest, TokenResponse
from security import crear_access_token, verificar_contraseña
from dependencias import obtener_usuario_actual
from schemas.usuario import UsuarioRead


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

@router.post("/token", summary="Obtener token OAuth2")
async def obtener_token_oauth2(formulario: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    correo_normalizado = formulario.username.lower()

    usuario = (
        db.query(Usuario)
        .filter(Usuario.correo == correo_normalizado)
        .first()
    )

    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    contraseña_correcta = verificar_contraseña(
        formulario.password,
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
    }

@router.get("/me", response_model=UsuarioRead, summary="Obtener usuario autenticado")
async def obtener_mi_perfil(usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    return usuario_actual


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