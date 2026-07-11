from uuid import UUID
from pydantic import BaseModel, ConfigDict


class ProductoBase(BaseModel):
    nombre: str
    tipo: str | None = None
    descripcion: str | None = None
    precio: int


class ProductoCreate(ProductoBase):
    pass


class ProductoUpdate(BaseModel):
    nombre: str | None = None
    tipo: str | None = None
    descripcion: str | None = None
    precio: int | None = None


class ProductoRead(ProductoBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
