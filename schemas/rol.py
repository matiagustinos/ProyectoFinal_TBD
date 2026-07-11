from uuid import UUID
from pydantic import BaseModel, ConfigDict


class RolBase(BaseModel):
    nombre: str


class RolCreate(RolBase):
    pass


class RolRead(RolBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID