from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import Rol, Usuario
from dependencias import requerir_roles
from schemas.rol import RolCreate, RolRead


router = APIRouter(prefix="/roles", tags=["Roles"])


@router.get("/", response_model=list[RolRead],)
async def listar_roles(db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("administrador", "gerencia")
    )):
    return db.query(Rol).all()


@router.post("/", response_model=RolRead, status_code=status.HTTP_201_CREATED)
async def crear_rol(datos: RolCreate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("administrador")
    )):
    rol_existente = (
        db.query(Rol)
        .filter(Rol.nombre == datos.nombre)
        .first()
    )

    if rol_existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El rol ya existe",
        )

    nuevo_rol = Rol(
        nombre=datos.nombre,
    )

    db.add(nuevo_rol)
    db.commit()
    db.refresh(nuevo_rol)

    return nuevo_rol


@router.get("/{rol_id}", response_model=RolRead)
async def obtener_rol(rol_id: UUID, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("administrador", "gerencia")
    )):
    rol = (
        db.query(Rol)
        .filter(Rol.id == rol_id)
        .first()
    )

    if not rol:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rol no encontrado",
        )

    return rol