# Sistema de Gestión de Encargos - Nanuc Patagonia

Sistema web desarrollado con FastAPI, PostgreSQL, Vue 3 y Vuetify para gestionar usuarios, roles, sucursales, clientes, productos, encargos y pagos. Incluye autenticación JWT y permisos según el rol del usuario.

## Base de datos

El proyecto utiliza PostgreSQL con los siguientes datos:

- Base de datos: `db_encargos`
- Usuario: `usuario_db`
- Contraseña: `123456`
- Host: `localhost`
- Puerto: `5432`

El respaldo se encuentra en: `database/db_encargos.dump`

Por ende, para el uso de la BD (quizás) es necesario: 

```text
-----------------------------------------------
CREATE USER usuario_db WITH PASSWORD '123456';

CREATE DATABASE db_encargos
WITH OWNER usuario_db;

# Luego:
pg_restore -U usuario_db -h localhost -d db_encargos database/db_encargos.dump
-----------------------------------------------
```

El respaldo incluye datos de prueba para revisar las principales funciones del sistema:

Usuarios:
- admin@example.com / 1234
- gerente@example.com / 1234
- vendedor@example.com / 1234
- produccion@example.com / 1234

Objetos cargados:
- 4 roles
- 2 sucursales
- 4 usuarios
- 3 clientes
- 4 productos
- Encargos para hoy, mañana, pendientes, entregados y anulados
- Pagos pendientes, abonados y completados

Backend: http://127.0.0.1:8000
Swagger: http://127.0.0.1:8000/docs
Frontend: http://127.0.0.1:5173
