from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine

from routers.auth import router as auth_router
from routers.usuarios import router as usuarios_router
from routers.roles import router as roles_router
from routers.sucursales import router as sucursales_router
from routers.clientes import router as clientes_router
from routers.productos import router as productos_router
from routers.encargos import router as encargos_router
from routers.pagos import router as pagos_router


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="API de Encargos",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(usuarios_router)
app.include_router(roles_router)
app.include_router(sucursales_router)
app.include_router(clientes_router)
app.include_router(productos_router)
app.include_router(encargos_router)
app.include_router(pagos_router)


@app.get("/")
async def inicio():
    return {
        "mensaje": "API de encargos funcionando correctamente"
    }