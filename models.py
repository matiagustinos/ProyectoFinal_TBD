import uuid
from datetime import date, time

from sqlalchemy import String, ForeignKey, Date, Time, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Rol(Base):
    __tablename__ = "roles"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    nombre: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    usuarios = relationship("Usuario", back_populates="rol")


class Sucursal(Base):
    __tablename__ = "sucursales"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    direccion: Mapped[str | None] = mapped_column(String(150), nullable=True)
    ciudad: Mapped[str | None] = mapped_column(String(100), nullable=True)

    usuarios = relationship("Usuario", back_populates="sucursal")
    encargos = relationship("Encargo", back_populates="sucursal")


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)

    # En la base de datos se guarda como String.
    # La validación como correo se hace en schemas.py con EmailStr.
    correo: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    contraseña: Mapped[str] = mapped_column(String(255), nullable=False)

    rol_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("roles.id"),
        nullable=False
    )

    sucursal_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sucursales.id"),
        nullable=True
    )

    rol = relationship("Rol", back_populates="usuarios")
    sucursal = relationship("Sucursal", back_populates="usuarios")
    encargos = relationship("Encargo", back_populates="usuario")


class Cliente(Base):
    __tablename__ = "clientes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    telefono: Mapped[str] = mapped_column(String(30), nullable=False)

    # También se valida como EmailStr en schemas.py
    correo: Mapped[str | None] = mapped_column(String(100), nullable=True)

    encargos = relationship("Encargo", back_populates="cliente")


class Producto(Base):
    __tablename__ = "productos"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    tipo: Mapped[str | None] = mapped_column(String(100), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    precio: Mapped[int] = mapped_column(Integer, nullable=False)

    detalles = relationship("DetalleEncargo", back_populates="producto")


class Encargo(Base):
    __tablename__ = "encargos"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )

    cliente_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("clientes.id"),
        nullable=False
    )

    usuario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("usuarios.id"),
        nullable=False
    )

    sucursal_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sucursales.id"),
        nullable=False
    )

    fecha_registro: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_retiro: Mapped[date] = mapped_column(Date, nullable=False)
    hora_retiro: Mapped[time] = mapped_column(Time, nullable=False)

    modalidad: Mapped[str] = mapped_column(String(50), nullable=False)
    estado_encargo: Mapped[str] = mapped_column(String(50), default="pendiente", nullable=False)
    estado_pago: Mapped[str] = mapped_column(String(50), default="pendiente", nullable=False)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)

    cliente = relationship("Cliente", back_populates="encargos")
    usuario = relationship("Usuario", back_populates="encargos")
    sucursal = relationship("Sucursal", back_populates="encargos")

    detalles = relationship(
        "DetalleEncargo",
        back_populates="encargo",
        cascade="all, delete-orphan"
    )

    pagos = relationship(
        "Pago",
        back_populates="encargo",
        cascade="all, delete-orphan"
    )


class DetalleEncargo(Base):
    __tablename__ = "detalle_encargo"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )

    encargo_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("encargos.id"),
        nullable=False
    )

    producto_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("productos.id"),
        nullable=False
    )

    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
    precio_unitario: Mapped[int] = mapped_column(Integer, nullable=False)
    subtotal: Mapped[int] = mapped_column(Integer, nullable=False)

    encargo = relationship("Encargo", back_populates="detalles")
    producto = relationship("Producto", back_populates="detalles")


class Pago(Base):
    __tablename__ = "pagos"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )

    encargo_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("encargos.id"),
        nullable=False
    )

    monto: Mapped[int] = mapped_column(Integer, nullable=False)
    metodo_pago: Mapped[str] = mapped_column(String(50), nullable=False)
    fecha_pago: Mapped[date] = mapped_column(Date, nullable=False)
    estado_pago: Mapped[str] = mapped_column(String(50), default="pagado", nullable=False)

    encargo = relationship("Encargo", back_populates="pagos")