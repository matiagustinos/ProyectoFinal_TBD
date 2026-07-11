from uuid import UUID
from pydantic import BaseModel, EmailStr, ConfigDict


class ClienteBase(BaseModel):
    nombre: str
    telefono: str
    correo: EmailStr | None = None


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(BaseModel):
    nombre: str | None = None
    telefono: str | None = None
    correo: EmailStr | None = None


class ClienteRead(ClienteBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
