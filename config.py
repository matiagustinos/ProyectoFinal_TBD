from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SECRET_KEY: str = "clave_super_segura_y_secreta"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTOS: int = 15

    class Config:
        env_file  = ".env"

settings = Settings()