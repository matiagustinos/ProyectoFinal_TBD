from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from dependencias import obtener_usuario_actual, requerir_roles
from models import DetalleEncargo, Encargo, Pago, Usuario
from schemas.pago import PagoCreate, PagoRead, PagoUpdate


router = APIRouter(prefix="/pagos", tags=["Pagos"])

# =========== FUNCIÓN AUXILIAR ===========

def obtener_total_encargo(encargo_id: UUID,db: Session) -> int:
    total = (
        db.query(
            func.coalesce(
                func.sum(DetalleEncargo.subtotal),
                0,
            )
        )
        .filter(DetalleEncargo.encargo_id == encargo_id)
        .scalar()
    )

    return int(total)


def obtener_total_pagado(encargo_id: UUID,db: Session) -> int:
    total = (
        db.query(
            func.coalesce(
                func.sum(Pago.monto),
                0,
            )
        )
        .filter(Pago.encargo_id == encargo_id)
        .scalar()
    )

    return int(total)


def recalcular_estado_pago(encargo: Encargo,db: Session) -> None:
    total_encargo = obtener_total_encargo(
        encargo.id,
        db,
    )

    total_pagado = obtener_total_pagado(
        encargo.id,
        db,
    )

    if total_pagado <= 0:
        encargo.estado_pago = "pendiente"

    elif total_pagado < total_encargo:
        encargo.estado_pago = "abonado"

    else:
        encargo.estado_pago = "pagado"


# =========== ENDPOINTS ===========

@router.get("/", response_model=list[PagoRead])
async def listar_pagos(db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("gerencia", "administrador", "vendedor")
    )):
    return db.query(Pago).all()


@router.post("/", response_model=PagoRead, status_code=status.HTTP_201_CREATED)
async def registrar_pago(datos: PagoCreate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("vendedor", "gerencia", "administrador")
    )):
    encargo = (
        db.query(Encargo)
        .filter(Encargo.id == datos.encargo_id)
        .first()
    )

    if encargo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El encargo indicado no existe",
        )

    if datos.monto <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El monto del pago debe ser mayor que cero",
        )

    if encargo.estado_encargo == "anulado":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede registrar un pago en un encargo anulado",
        )

    total_encargo = (
        db.query(func.coalesce(func.sum(DetalleEncargo.subtotal), 0))
        .filter(DetalleEncargo.encargo_id == encargo.id)
        .scalar()
    )

    total_pagado_anteriormente = (
        db.query(func.coalesce(func.sum(Pago.monto), 0))
        .filter(Pago.encargo_id == encargo.id)
        .scalar()
    )

    nuevo_total_pagado = total_pagado_anteriormente + datos.monto

    if nuevo_total_pagado > total_encargo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"El pago supera el saldo del encargo. "
                f"Total del encargo: ${total_encargo}, "
                f"pagado anteriormente: ${total_pagado_anteriormente}"
            ),
        )

    try:
        nuevo_pago = Pago(
            encargo_id=datos.encargo_id,
            monto=datos.monto,
            metodo_pago=datos.metodo_pago,
            fecha_pago=datos.fecha_pago,
            estado_pago="pagado",
        )

        db.add(nuevo_pago)
        db.flush()

        recalcular_estado_pago(encargo,db)

        db.commit()
        db.refresh(nuevo_pago)

        return nuevo_pago

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ocurrió un error al registrar el pago",
        )


@router.get("/encargo/{encargo_id}", response_model=list[PagoRead])
async def listar_pagos_del_encargo(encargo_id: UUID, db: Session = Depends(get_db),usuario_actual: Usuario = Depends(
        requerir_roles("vendedor", "gerencia", "administrador")
    )):
    encargo = (
        db.query(Encargo)
        .filter(Encargo.id == encargo_id)
        .first()
    )

    if encargo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Encargo no encontrado",
        )

    return (
        db.query(Pago)
        .filter(Pago.encargo_id == encargo_id)
        .all()
    )


@router.get("/{pago_id}", response_model=PagoRead)
async def obtener_pago(pago_id: UUID, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("gerencia", "administrador", "vendedor")
    )):
    pago = (
        db.query(Pago)
        .filter(Pago.id == pago_id)
        .first()
    )

    if pago is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pago no encontrado",
        )

    return pago


@router.patch("/{pago_id}", response_model=PagoRead)
async def actualizar_pago(pago_id: UUID, datos: PagoUpdate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("gerencia", "administrador")
    )):
    pago = (
        db.query(Pago)
        .filter(Pago.id == pago_id)
        .first()
    )

    if pago is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pago no encontrado",
        )

    encargo = (
        db.query(Encargo)
        .filter(Encargo.id == pago.encargo_id)
        .first()
    )

    if encargo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El encargo asociado al pago no existe",
        )

    cambios = datos.model_dump(exclude_unset=True)

    if not cambios:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se enviaron datos para actualizar",
        )

    if "monto" in cambios:
        nuevo_monto = cambios["monto"]

        if nuevo_monto <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El monto debe ser mayor que cero",
            )

        total_encargo = obtener_total_encargo(encargo.id, db)

        total_pagado = obtener_total_pagado(encargo.id, db)

        nuevo_total_pagado = (total_pagado - pago.monto + nuevo_monto)

        if nuevo_total_pagado > total_encargo:
            saldo_disponible = (
                total_encargo
                - (total_pagado - pago.monto)
            )

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "El nuevo monto supera el saldo disponible. "
                    f"El monto máximo permitido es ${saldo_disponible}"
                ),
            )

    try:
        for campo, valor in cambios.items():
            setattr(pago, campo, valor)

        db.flush()

        recalcular_estado_pago(encargo, db)

        db.commit()
        db.refresh(pago)

        return pago

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ocurrió un error al actualizar el pago",
        )
    

@router.delete("/{pago_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_pago(pago_id: UUID, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
    requerir_roles("gerencia", "administrador")
    )):
    pago = (
        db.query(Pago)
        .filter(Pago.id == pago_id)
        .first()
    )

    if pago is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pago no encontrado",
        )

    encargo = (
        db.query(Encargo)
        .filter(Encargo.id == pago.encargo_id)
        .first()
    )

    if encargo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El encargo asociado al pago no existe",
        )

    try:
        db.delete(pago)

        db.flush()

        recalcular_estado_pago(encargo, db)

        db.commit()

        return None

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ocurrió un error al eliminar el pago",
        )