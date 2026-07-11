from datetime import date
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class PagoBase(BaseModel):
    encargo_id: UUID
    monto: int
    metodo_pago: str
    fecha_pago: date


class PagoCreate(PagoBase):
    pass


class PagoUpdate(BaseModel):
    monto: int | None = None
    metodo_pago: str | None = None
    fecha_pago: date | None = None
    estado_pago: str | None = None


class PagoRead(PagoBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    estado_pago: str
