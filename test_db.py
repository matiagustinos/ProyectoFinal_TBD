from database import engine

try:
    with engine.connect() as conn:
        print("Conexion exitosa")
except Exception as e:
    print(e)