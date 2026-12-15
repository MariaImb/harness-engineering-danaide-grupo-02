# Plan 001 — Tickets

## Enfoque

Implementar MDA-1 sobre el stack de la constitución: un servicio FastAPI + PostgreSQL con SQLAlchemy 2 y Alembic, pruebas con pytest, lint con Ruff, y Docker Compose para API y base. El comportamiento (qué) está en [spec.md](./spec.md) (R1–R22); este plan solo fija el cómo.

## Decisiones por defecto (cómo)

| Decisión | Por qué | Alternativa descartada | R |
| --- | --- | --- | --- |
| Layout `app/` + `tests/`, empaquetado con `pyproject.toml` | Proyecto nuevo; un solo servicio API | Monorepo con varios servicios | — |
| Dependencia FastAPI que lee `X-User-Id` y resuelve el usuario en DB | Encaja con R3–R7 sin middleware global opaco | Middleware que muta `request.state` | R3–R7 |
| Tablas `users` y `tickets`; seed de usuarios en migración Alembic | Precarga fija al levantar el schema; sin runtime de alta | Seed solo en fixture de test | R1, R2 |
| Sin router de `/users`: la app no registra esas rutas | Cumple R2 con el 404 de ruta inexistente de FastAPI | Router stub que responde a mano | R2 |
| Modelos/schemas Pydantic v2 con `model_config extra="forbid"` y validators de trim/longitud | Cubre R9, R10, R16, R18, R20 en el borde HTTP | Validar a mano en el service | R9, R10, R16, R18, R20 |
| `ticket.id` = `uuid.uuid4()` al insertar; columna UUID en Postgres | Cumple R21 sin secuencia | `SERIAL` / ULID | R21 |
| Columna `created_at` (timestamptz, default now) solo para ordenar el listado | Implementa R17; no se expone en el JSON | Ordenar por `id` lexicográfico | R17 |
| Tests con `TestClient` + Postgres de prueba (Compose o contenedor de test) | Misma base que producción | SQLite en memoria como “prod” | — |
| Un `docker-compose.yml` con servicios `api` y `db` | Gate de calidad de la constitución | Solo documentación de arranque local | — |

## Contrato HTTP

El spec dice qué hace cada operación; acá está cómo se expone. Los cuerpos van en JSON, con los nombres de campo de R21.

| Operación | Ruta | Éxito | R |
| --- | --- | --- | --- |
| Crear un ticket | `POST /tickets` | `201` con el ticket | R8, R22 |
| Consultar un ticket | `GET /tickets/{ticket_id}` | `200` con el ticket | R12, R22 |
| Listar los tickets | `GET /tickets` | `200` con un array (`[]` si no hay) | R14, R15, R22 |

Los rechazos de R19 devuelven `{"detail": {"cause": "<causa>", "message": "<mensaje>"}}`, con las causas y los mensajes exactos del spec:

| `cause` | Código | R |
| --- | --- | --- |
| `missing_credentials` | `401` | R4 |
| `unknown_user` | `401` | R5 |
| `forbidden_role` | `403` | R6, R7 |
| `invalid_data` | `422` | R9, R10, R16, R18 |
| `ticket_not_found` | `404` | R13 |

`POST /users` y `PATCH /users/{id}` no existen: responden `404` sin el cuerpo de R19 (R2).

## Validación

La fase cierra cuando:

1. `pytest` pasa (cubre R1–R22).
2. `ruff check` pasa.
3. `docker compose up` levanta API + PostgreSQL; un agente puede crear y consultar un ticket de punta a punta.
