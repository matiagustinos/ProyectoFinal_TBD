from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# DB: "db_encargos"
# USUARIO: "usuario_db"
# CONTRASEÑA: "123456"
DATABASE_URL = "postgresql+psycopg://usuario_db:123456@localhost:5432/db_encargos"

engine = create_engine(
    DATABASE_URL,
    echo=True
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()