from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from dependencias import obtener_usuario_actual, requerir_roles
from models import Cliente, Usuario
from schemas.cliente import (
    ClienteCreate,
    ClienteRead,
    ClienteUpdate,
)


router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.get("/", response_model=list[ClienteRead])
async def listar_clientes(db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    return db.query(Cliente).all()


@router.post("/", response_model=ClienteRead, status_code=status.HTTP_201_CREATED)
async def crear_cliente(datos: ClienteCreate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("vendedor", "gerencia", "administrador"))
        ):
    nuevo_cliente = Cliente(
        nombre=datos.nombre,
        telefono=datos.telefono,
        correo=(
            str(datos.correo).lower()
            if datos.correo is not None
            else None
        ),
    )

    db.add(nuevo_cliente)
    db.commit()
    db.refresh(nuevo_cliente)

    return nuevo_cliente


@router.get("/{cliente_id}", response_model=ClienteRead)
async def obtener_cliente(cliente_id: UUID, db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    cliente = (
        db.query(Cliente)
        .filter(Cliente.id == cliente_id)
        .first()
    )

    if not cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente no encontrado",
        )

    return cliente


@router.patch("/{cliente_id}",response_model=ClienteRead)
async def actualizar_cliente(cliente_id: UUID,datos: ClienteUpdate,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("vendedor", "gerencia", "administrador"))
        ):
    cliente = (
        db.query(Cliente)
        .filter(Cliente.id == cliente_id)
        .first()
    )

    if not cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente no encontrado",
        )

    cambios = datos.model_dump(exclude_unset=True)

    if "correo" in cambios and cambios["correo"] is not None:
        cambios["correo"] = str(cambios["correo"]).lower()

    for campo, valor in cambios.items():
        setattr(cliente, campo, valor)

    db.commit()
    db.refresh(cliente)

    return cliente


@router.delete("/{cliente_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_cliente(cliente_id: UUID, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("gerencia", "administrador")
    )):
    cliente = (
        db.query(Cliente)
        .filter(Cliente.id == cliente_id)
        .first()
    )

    if not cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente no encontrado",
        )

    if cliente.encargos:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "No se puede eliminar el cliente porque tiene "
                "encargos asociados"
            ),
        )

    db.delete(cliente)
    db.commit()

    return None