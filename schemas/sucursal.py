from uuid import UUID
from pydantic import BaseModel, ConfigDict


class SucursalBase(BaseModel):
    nombre: str
    direccion: str | None = None
    ciudad: str | None = None


class SucursalCreate(SucursalBase):
    pass


class SucursalUpdate(BaseModel):
    nombre: str | None = None
    direccion: str | None = None
    ciudad: str | None = None


class SucursalRead(SucursalBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID