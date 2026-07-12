from uuid import UUID
from pydantic import BaseModel, EmailStr, ConfigDict

class UsuarioBase(BaseModel):
    nombre: str
    correo: EmailStr
    rol_id: UUID
    sucursal_id: UUID | None = None


class UsuarioCreate(UsuarioBase):
    contraseña: str


class UsuarioUpdate(BaseModel):
    nombre: str | None = None
    correo: EmailStr | None = None
    contraseña: str | None = None
    rol_id: UUID | None = None
    sucursal_id: UUID | None = None


class UsuarioRead(UsuarioBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID


class LoginRequest(BaseModel):
    correo: EmailStr
    contraseña: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    usuario: UsuarioRead