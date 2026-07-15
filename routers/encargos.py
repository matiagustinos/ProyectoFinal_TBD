from datetime import date, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, selectinload

from database import get_db
from dependencias import obtener_usuario_actual, requerir_roles
from models import (
    Cliente,
    DetalleEncargo,
    Encargo,
    Producto,
    Sucursal,
    Usuario,
)
from schemas.encargo import (
    EncargoCreate,
    EncargoDetalleRead,
    EncargoRead,
    EncargoUpdate,
    EstadoEncargoUpdate,
)


router = APIRouter(prefix="/encargos",tags=["Encargos"])


@router.get("/", response_model=list[EncargoRead])
async def listar_encargos(
    fecha_retiro: date | None = None,
    sucursal_id: UUID | None = None,
    cliente_id: UUID | None = None,
    estado: str | None = None,
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual),
):
    consulta = db.query(Encargo)

    if fecha_retiro is not None:
        consulta = consulta.filter(
            Encargo.fecha_retiro == fecha_retiro
        )

    if sucursal_id is not None:
        consulta = consulta.filter(
            Encargo.sucursal_id == sucursal_id
        )

    if cliente_id is not None:
        consulta = consulta.filter(
            Encargo.cliente_id == cliente_id
        )

    if estado is not None:
        consulta = consulta.filter(
            Encargo.estado_encargo == estado
        )

    return (
        consulta
        .order_by(
            Encargo.fecha_retiro.asc(),
            Encargo.hora_retiro.asc(),
        )
        .all()
    )


@router.post("/", response_model=EncargoDetalleRead, status_code=status.HTTP_201_CREATED)
async def crear_encargo(datos: EncargoCreate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("vendedor", "producción", "administrador")
    )):
    cliente = (
        db.query(Cliente)
        .filter(Cliente.id == datos.cliente_id)
        .first()
    )

    if cliente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El cliente indicado no existe",
        )

    usuario = (
        db.query(Usuario)
        .filter(Usuario.id == datos.usuario_id)
        .first()
    )

    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El usuario indicado no existe",
        )

    sucursal = (
        db.query(Sucursal)
        .filter(Sucursal.id == datos.sucursal_id)
        .first()
    )

    if sucursal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La sucursal indicada no existe",
        )

    if datos.fecha_retiro < date.today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La fecha de retiro no puede estar en el pasado",
        )

    if not datos.productos:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El encargo debe incluir al menos un producto",
        )

    for item in datos.productos:
        if item.cantidad <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La cantidad de cada producto debe ser mayor que cero",
            )

    try:
        nuevo_encargo = Encargo(
            cliente_id=datos.cliente_id,
            usuario_id=datos.usuario_id,
            sucursal_id=datos.sucursal_id,
            fecha_registro=date.today(),
            fecha_retiro=datos.fecha_retiro,
            hora_retiro=datos.hora_retiro,
            modalidad=datos.modalidad,
            estado_encargo="pendiente",
            estado_pago="pendiente",
            observaciones=datos.observaciones,
        )

        db.add(nuevo_encargo)
        db.flush()

        for item in datos.productos:
            producto = (
                db.query(Producto)
                .filter(Producto.id == item.producto_id)
                .first()
            )

            if producto is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=(
                        f"El producto con ID "
                        f"{item.producto_id} no existe"
                    ),
                )

            detalle = DetalleEncargo(
                encargo_id=nuevo_encargo.id,
                producto_id=producto.id,
                cantidad=item.cantidad,
                precio_unitario=producto.precio,
                subtotal=producto.precio * item.cantidad,
            )

            db.add(detalle)

        db.commit()

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ocurrió un error al registrar el encargo",
        )

    encargo_creado = (
        db.query(Encargo)
        .options(selectinload(Encargo.detalles))
        .filter(Encargo.id == nuevo_encargo.id)
        .first()
    )

    return encargo_creado


@router.get("/hoy", response_model=list[EncargoRead])
async def listar_encargos_de_hoy(db: Session = Depends(get_db), 
    usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    return (
        db.query(Encargo)
        .filter(Encargo.fecha_retiro == date.today())
        .order_by(Encargo.hora_retiro.asc())
        .all()
    )


@router.get("/manana", response_model=list[EncargoRead])
async def listar_encargos_de_mañana(db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    fecha_de_mañana = date.today() + timedelta(days=1)

    return (
        db.query(Encargo)
        .filter(Encargo.fecha_retiro == fecha_de_mañana)
        .order_by(Encargo.hora_retiro.asc())
        .all()
    )


@router.get("/pendientes",response_model=list[EncargoRead])
async def listar_encargos_pendientes(db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    return (
        db.query(Encargo)
        .filter(Encargo.estado_encargo == "pendiente")
        .order_by(
            Encargo.fecha_retiro.asc(),
            Encargo.hora_retiro.asc(),
        )
        .all()
    )


@router.get("/entregados",response_model=list[EncargoRead],)
async def listar_encargos_entregados(db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    return (
        db.query(Encargo)
        .filter(Encargo.estado_encargo == "entregado")
        .order_by(Encargo.fecha_retiro.desc())
        .all()
    )


@router.get(
    "/por-dia",
    response_model=list[EncargoDetalleRead],
)
async def listar_encargos_por_dia(
    fecha: date = Query(
        ...,
        description="Fecha de retiro en formato AAAA-MM-DD",
    ),
    db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        obtener_usuario_actual
    ),
):
    encargos = (
        db.query(Encargo)
        .options(
            selectinload(Encargo.detalles),
            selectinload(Encargo.pagos),
        )
        .filter(Encargo.fecha_retiro == fecha)
        .order_by(Encargo.hora_retiro.asc())
        .all()
    )

    return encargos


@router.get(
    "/por-fechas",
    response_model=list[EncargoDetalleRead],
)
async def listar_encargos_entre_fechas(
    fecha_inicio: date = Query(
        ...,
        description="Fecha inicial en formato AAAA-MM-DD",
    ),
    fecha_fin: date = Query(
        ...,
        description="Fecha final en formato AAAA-MM-DD",
    ),
    db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(
        obtener_usuario_actual
    ),
):
    if fecha_inicio > fecha_fin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "La fecha de inicio no puede ser "
                "posterior a la fecha final"
            ),
        )

    encargos = (
        db.query(Encargo)
        .options(
            selectinload(Encargo.detalles),
            selectinload(Encargo.pagos),
        )
        .filter(
            Encargo.fecha_retiro.between(
                fecha_inicio,
                fecha_fin,
            )
        )
        .order_by(
            Encargo.fecha_retiro.asc(),
            Encargo.hora_retiro.asc(),
        )
        .all()
    )

    return encargos


@router.get("/{encargo_id}", response_model=EncargoDetalleRead)
async def obtener_encargo(encargo_id: UUID,db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    encargo = (
        db.query(Encargo)
        .options(selectinload(Encargo.detalles))
        .filter(Encargo.id == encargo_id)
        .first()
    )

    if encargo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Encargo no encontrado",
        )

    return encargo


@router.patch("/{encargo_id}", response_model=EncargoRead)
async def actualizar_encargo(encargo_id: UUID, datos: EncargoUpdate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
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

    cambios = datos.model_dump(exclude_unset=True)

    if "cliente_id" in cambios:
        cliente = (
            db.query(Cliente)
            .filter(Cliente.id == cambios["cliente_id"])
            .first()
        )

        if cliente is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El cliente indicado no existe",
            )

    if "usuario_id" in cambios:
        usuario = (
            db.query(Usuario)
            .filter(Usuario.id == cambios["usuario_id"])
            .first()
        )

        if usuario is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El usuario indicado no existe",
            )

    if "sucursal_id" in cambios:
        sucursal = (
            db.query(Sucursal)
            .filter(Sucursal.id == cambios["sucursal_id"])
            .first()
        )

        if sucursal is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La sucursal indicada no existe",
            )

    if (
        "fecha_retiro" in cambios
        and cambios["fecha_retiro"] < date.today()
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La fecha de retiro no puede estar en el pasado",
        )

    for campo, valor in cambios.items():
        setattr(encargo, campo, valor)

    db.commit()
    db.refresh(encargo)

    return encargo


@router.patch("/{encargo_id}/estado", response_model=EncargoRead)
async def actualizar_estado_encargo(encargo_id: UUID, datos: EstadoEncargoUpdate,db: Session = Depends(get_db),
    usuario_actual: Usuario = Depends(
        requerir_roles("producción", "vendedor", "gerencia", "administrador")
    )):
    estados_válidos = {
        "pendiente",
        "en producción",
        "listo",
        "entregado",
        "anulado",
    }

    estado_normalizado = datos.estado.strip().lower()

    if estado_normalizado not in estados_válidos:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Estado inválido. Los estados permitidos son: "
                "pendiente, en producción, listo, entregado y anulado"
            ),
        )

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
    
    if (estado_normalizado == "entregado" and encargo.estado_pago != "pagado"):
        raise HTTPException(
            status_code = status.HTTP_409_CONFLICT,
            detail=("El encargo no puede marcarse como entregado " \
            "hasta que el pago esté completo.")
        )

    encargo.estado_encargo = estado_normalizado

    db.commit()
    db.refresh(encargo)

    return encargo


@router.delete("/{encargo_id}", response_model=EncargoRead)
async def anular_encargo(encargo_id: UUID, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(
        requerir_roles("gerencia", "administrador")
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

    if encargo.estado_encargo == "entregado":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede anular un encargo que ya fue entregado",
        )

    encargo.estado_encargo = "anulado"

    db.commit()
    db.refresh(encargo)

    return encargo