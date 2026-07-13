from datetime import date, time
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from schemas.pago import PagoRead


class DetalleEncargoCreate(BaseModel):
    producto_id: UUID
    cantidad: int


class DetalleEncargoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)


    id: UUID
    producto_id: UUID
    cantidad: int
    precio_unitario: int
    subtotal: int



class DetalleEncargoUpdate(BaseModel):
    producto_id: UUID | None = None
    cantidad: int | None = None


class EncargoBase(BaseModel):
    cliente_id: UUID
    usuario_id: UUID
    sucursal_id: UUID
    fecha_retiro: date
    hora_retiro: time
    modalidad: str
    observaciones: str | None = None


class EncargoCreate(EncargoBase):
    productos: list[DetalleEncargoCreate]


class EncargoUpdate(BaseModel):
    cliente_id: UUID | None = None
    usuario_id: UUID | None = None
    sucursal_id: UUID | None = None
    fecha_retiro: date | None = None
    hora_retiro: time | None = None
    modalidad: str | None = None
    estado_encargo: str | None = None
    estado_pago: str | None = None
    observaciones: str | None = None


class EstadoEncargoUpdate(BaseModel):
    estado: str


class EstadoPagoUpdate(BaseModel):
    estado: str


class EncargoRead(EncargoBase):
    model_config = ConfigDict(from_attributes=True)


    id: UUID
    fecha_registro: date
    estado_encargo: str
    estado_pago: str


class EncargoDetalleRead(EncargoRead):
    detalles: list[DetalleEncargoRead] = Field(default_factory=list)
    pagos: list[PagoRead] = Field(default_factory=list)