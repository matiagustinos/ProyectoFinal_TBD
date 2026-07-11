from fastapi import FastAPI

from database import Base, engine

import models

app = FastAPI(
    title="API Encargos",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

@app.get("/")
def inicio():
    return {
        "mensaje": "API funcionando correctamente"
    }
