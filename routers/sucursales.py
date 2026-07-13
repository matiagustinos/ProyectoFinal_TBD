from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from dependencias import obtener_usuario_actual, requerir_roles
from models import Sucursal, Usuario
from schemas.sucursal import (
    SucursalCreate,
    SucursalRead,
    SucursalUpdate,
)


router = APIRouter(prefix="/sucursales",tags=["Sucursales"])


@router.get("/", response_model=list[SucursalRead])
async def listar_sucursales(db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual),
):
    return db.query(Sucursal).all()


@router.post("/", response_model=SucursalRead, status_code=status.HTTP_201_CREATED)
async def crear_sucursal(datos: SucursalCreate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("administrador", "gerencia")
    )):
    sucursal_existente = (
        db.query(Sucursal)
        .filter(Sucursal.nombre == datos.nombre)
        .first()
    )

    if sucursal_existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una sucursal con ese nombre",
        )

    nueva_sucursal = Sucursal(
        **datos.model_dump()
    )

    db.add(nueva_sucursal)
    db.commit()
    db.refresh(nueva_sucursal)

    return nueva_sucursal


@router.get("/{sucursal_id}", response_model=SucursalRead,)
async def obtener_sucursal(sucursal_id: UUID, db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual),
):
    sucursal = (
        db.query(Sucursal)
        .filter(Sucursal.id == sucursal_id)
        .first()
    )

    if not sucursal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sucursal no encontrada",
        )

    return sucursal


@router.patch("/{sucursal_id}", response_model=SucursalRead)
async def actualizar_sucursal(sucursal_id: UUID,datos: SucursalUpdate,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("administrador", "gerencia")
    )):
    sucursal = (
        db.query(Sucursal)
        .filter(Sucursal.id == sucursal_id)
        .first()
    )

    if not sucursal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sucursal no encontrada",
        )

    cambios = datos.model_dump(exclude_unset=True)

    if "nombre" in cambios:
        nombre_repetido = (
            db.query(Sucursal)
            .filter(
                Sucursal.nombre == cambios["nombre"],
                Sucursal.id != sucursal_id,
            )
            .first()
        )

        if nombre_repetido:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe una sucursal con ese nombre",
            )

    for campo, valor in cambios.items():
        setattr(sucursal, campo, valor)

    db.commit()
    db.refresh(sucursal)

    return sucursal