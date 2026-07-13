from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from dependencias import obtener_usuario_actual, requerir_roles
from models import Producto, Usuario
from schemas.producto import (
    ProductoCreate,
    ProductoRead,
    ProductoUpdate,
)


router = APIRouter(prefix="/productos",tags=["Productos"])


@router.get("/", response_model=list[ProductoRead])
async def listar_productos(db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual)
):
    return db.query(Producto).all()


@router.post("/", response_model=ProductoRead, status_code=status.HTTP_201_CREATED)
async def crear_producto(datos: ProductoCreate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("administrador", "gerencia")
    )):
    producto_existente = (
        db.query(Producto)
        .filter(Producto.nombre == datos.nombre)
        .first()
    )

    if producto_existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un producto con ese nombre",
        )

    if datos.precio < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El precio no puede ser negativo",
        )

    nuevo_producto = Producto(
        **datos.model_dump()
    )

    db.add(nuevo_producto)
    db.commit()
    db.refresh(nuevo_producto)

    return nuevo_producto


@router.get("/{producto_id}", response_model=ProductoRead)
async def obtener_producto(producto_id: UUID, db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    producto = (
        db.query(Producto)
        .filter(Producto.id == producto_id)
        .first()
    )

    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado",
        )

    return producto


@router.patch("/{producto_id}", response_model=ProductoRead)
async def actualizar_producto(producto_id: UUID, datos: ProductoUpdate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("administrador", "gerencia")
    )):
    producto = (
        db.query(Producto)
        .filter(Producto.id == producto_id)
        .first()
    )

    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado",
        )

    cambios = datos.model_dump(exclude_unset=True)

    if "precio" in cambios and cambios["precio"] < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El precio no puede ser negativo",
        )

    if "nombre" in cambios:
        producto_repetido = (
            db.query(Producto)
            .filter(
                Producto.nombre == cambios["nombre"],
                Producto.id != producto_id,
            )
            .first()
        )

        if producto_repetido:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe un producto con ese nombre",
            )

    for campo, valor in cambios.items():
        setattr(producto, campo, valor)

    db.commit()
    db.refresh(producto)

    return producto


@router.delete("/{producto_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_producto(producto_id: UUID, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("administrador", "gerencia")
    )):
    producto = (
        db.query(Producto)
        .filter(Producto.id == producto_id)
        .first()
    )

    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado",
        )

    if producto.detalles:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "No se puede eliminar el producto porque está "
                "asociado a uno o más encargos"
            ),
        )

    db.delete(producto)
    db.commit()

    return None