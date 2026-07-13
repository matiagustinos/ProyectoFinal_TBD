from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import get_db
from models import Rol, Sucursal, Usuario
from schemas.usuario import UsuarioCreate, UsuarioRead, UsuarioUpdate
from security import encriptar_contraseña, verificar_token
from dependencias import requerir_roles


router = APIRouter(prefix="/usuarios",tags=["Usuarios"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="usuarios/login")


@router.get("/", response_model=list[UsuarioRead])
async def listar_usuarios(db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("administrador", "gerencia")
    )):
    return db.query(Usuario).all()


@router.post("/", response_model=UsuarioRead, status_code=status.HTTP_201_CREATED)
async def crear_usuario(datos: UsuarioCreate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("administrador")
    )):
    correo_normalizado = str(datos.correo).lower()

    usuario_existente = (
        db.query(Usuario)
        .filter(Usuario.correo == correo_normalizado)
        .first()
    )

    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El correo ya está registrado",
        )

    rol = (db.query(Rol).filter(Rol.id == datos.rol_id).first())

    if not rol:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El rol indicado no existe",
        )

    if datos.sucursal_id is not None:
        sucursal = (
            db.query(Sucursal)
            .filter(Sucursal.id == datos.sucursal_id)
            .first()
        )

        if not sucursal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La sucursal indicada no existe",
            )

    nuevo_usuario = Usuario(
        nombre=datos.nombre,
        correo=correo_normalizado,
        contraseña=encriptar_contraseña(datos.contraseña),
        rol_id=datos.rol_id,
        sucursal_id=datos.sucursal_id,
    )

    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)

    return nuevo_usuario


@router.get("/{usuario_id}", response_model=UsuarioRead)
async def obtener_usuario(usuario_id: UUID, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("administrador", "gerencia")
    )):
    usuario = (
        db.query(Usuario)
        .filter(Usuario.id == usuario_id)
        .first()
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado",
        )

    return usuario


@router.patch("/{usuario_id}", response_model=UsuarioRead)
async def actualizar_usuario(usuario_id: UUID, datos: UsuarioUpdate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("administrador")
    )):
    usuario = (
        db.query(Usuario)
        .filter(Usuario.id == usuario_id)
        .first()
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado",
        )

    cambios = datos.model_dump(exclude_unset=True)

    if "correo" in cambios:
        correo_normalizado = str(cambios["correo"]).lower()

        correo_existente = (
            db.query(Usuario)
            .filter(
                Usuario.correo == correo_normalizado,
                Usuario.id != usuario_id,
            )
            .first()
        )

        if correo_existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El correo ya está registrado",
            )

        cambios["correo"] = correo_normalizado

    if "rol_id" in cambios:
        rol = (
            db.query(Rol)
            .filter(Rol.id == cambios["rol_id"])
            .first()
        )

        if not rol:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El rol indicado no existe",
            )

    if (
        "sucursal_id" in cambios
        and cambios["sucursal_id"] is not None
    ):
        sucursal = (
            db.query(Sucursal)
            .filter(Sucursal.id == cambios["sucursal_id"])
            .first()
        )

        if not sucursal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La sucursal indicada no existe",
            )

    if "contraseña" in cambios:
        cambios["contraseña"] = encriptar_contraseña(
            cambios["contraseña"]
        )

    for campo, valor in cambios.items():
        setattr(usuario, campo, valor)

    db.commit()
    db.refresh(usuario)

    return usuario


async def obtener_usuario_actual(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = verificar_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Token inválido"
        )

    usuario = (
        db.query(Usuario)
        .filter(Usuario.id == UUID(payload["sub"]))
        .first()
    )

    if usuario is None:
        raise HTTPException(
            status_code=401,
            detail="Usuario no encontrado"
        )

    return usuario