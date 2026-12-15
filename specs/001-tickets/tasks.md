# Tasks 001 — Tickets

Cada tarea: escribir el test → verlo fallar → escribir el código mínimo. Las críticas van marcadas **[crítica]**.

El qué está en [spec.md](./spec.md) (R1–R22). El cómo, en [plan.md](./plan.md).

Cuerpo de error R19 (cuando aplica): `{"detail": {"cause": "<causa>", "message": "<mensaje>"}}` con el mensaje exacto del spec. Las rutas, los códigos y este formato están en el [contrato HTTP del plan](./plan.md#contrato-http).

El nombre de cada test empieza con `test_r<n>_`, el número del criterio que cubre: lo exige `gates/trazabilidad.py`.

- [x] **T1. Esqueleto del proyecto** **[crítica]**
  - **R:** — (habilita el resto; stack de la constitución / plan)
  - **Deps:** ninguna
  - **Test:** un test de humo importa la app FastAPI (`app.main:app`).
  - **Ver fallar:** no existe el paquete / la app.
  - **Código:** layout `app/` + `tests/`, `pyproject.toml`, Ruff, Dockerfile, `docker-compose.yml` (`api` + `db`), Alembic vacío. Tests preparados para `TestClient` + Postgres de prueba.

- [x] **T2. Modelo y seed de usuarios** **[crítica]**
  - **R:** R1
  - **Deps:** T1
  - **Test:** con la DB de prueba, existen exactamente `agent-1` (`agente`) y `ops-1` (`operaciones`); cada uno con un solo rol.
  - **Ver fallar:** sin tablas ni seed.
  - **Código:** tabla `users`, migración Alembic + seed de los dos usuarios sintéticos (plan).

- [x] **T3. Sin alta/cambio de usuarios**
  - **R:** R2
  - **Deps:** T2
  - **Test:**
    - `POST /users` y `PATCH /users/agent-1` → `404`;
    - el cuerpo **no** usa el formato R19 (sin `detail.cause` / `detail.message` de R19);
    - siguen existiendo solo `agent-1` y `ops-1`.
  - **Ver fallar:** hay router de usuarios, o el 404 trae cuerpo R19, o el seed muda.
  - **Código:** sin router de `/users`; FastAPI responde 404 de ruta inexistente (plan).

- [x] **T4. Identidad por `X-User-Id`** **[crítica]**
  - **R:** R3, R4, R5, R19
  - **Deps:** T2
  - **Test:**
    - dependencia: con `X-User-Id: agent-1` resuelve rol `agente`; con ausente/vacío o desconocido falla con la causa correspondiente;
    - (sobre rutas de tickets, cuando existan en T6+) sin header o vacío → `401`, `cause=missing_credentials`, mensaje exacto R19, sin datos de tickets;
    - `X-User-Id` desconocido → `401`, `cause=unknown_user`, mensaje exacto R19, sin datos de tickets.
  - **Ver fallar:** no hay dependencia de auth.
  - **Código:** dependencia FastAPI que lee `X-User-Id` y resuelve el usuario en DB (plan).

- [x] **T5. Rol sin permiso (antes que el body)** **[crítica]**
  - **R:** R6, R7, R19, R22
  - **Deps:** T4, T6
  - **Test:**
    - `ops-1` en `POST /tickets`, `GET /tickets/{id}`, `GET /tickets` → `403`, `cause=forbidden_role`, mensaje exacto R19, sin datos de tickets;
    - `ops-1` en `POST /tickets` con body inválido → `forbidden_role`, no `invalid_data` (R7).
  - **Ver fallar:** no hay chequeo de rol / se valida el body antes.
  - **Código:** exigir rol `agente` en las operaciones de tickets antes de validar o persistir.

- [x] **T6. Crear ticket válido** **[crítica]**
  - **R:** R8, R11, R21, R22
  - **Deps:** T4, T2
  - **Test:**
    - `POST /tickets` como `agent-1` con `client`, `category`, `priority`, `description` → `201` y solo `id`, `client`, `category`, `priority`, `description`;
    - `id` es UUID v4 string;
    - dos creates con los mismos datos → dos `id` distintos (R11);
    - prioridades exactas `baja` / `media` / `alta` / `urgente` aceptadas.
  - **Ver fallar:** no hay `POST /tickets` ni tabla `tickets`.
  - **Código:** tabla `tickets` (UUID + `created_at` interno, plan), migración, `POST /tickets` que persiste y devuelve el recurso.

- [x] **T7. Validación, trim y longitudes**
  - **R:** R8, R9, R10, R16, R18, R19, R20
  - **Deps:** T6
  - **Test:**
    - cada caso inválido → `422`, `cause=invalid_data`, mensaje exacto R19, y el conteo de tickets no crece:
      - falta cada campo; valor vacío; solo espacios (quedan vacíos tras trim);
      - prioridad distinta de las cuatro exactas, incl. mayúsculas / variantes (R10);
      - `client` > 120, `category` > 80, `description` > 2000 **caracteres Unicode tras trim** (R16);
      - campo extra en el body (R18);
    - `"  acme  "` en `client` (y análogos) → `201`; get/list devuelven el valor sin espacios laterales (R20);
    - `"  media  "` como prioridad → se acepta y devuelve `media`.
  - **Ver fallar:** acepta inválidos, no trimea, o no distingue la causa.
  - **Código:** schema Pydantic v2 con `extra="forbid"` + validators de trim / vacío / longitud (plan).

- [x] **T8. Consultar ticket por id** **[crítica]**
  - **R:** R12, R13, R19, R21, R22
  - **Deps:** T6
  - **Test:**
    - `GET /tickets/{ticket_id}` como `agent-1` con id existente → `200` con solo las claves R21;
    - id inexistente → `404`, `cause=ticket_not_found`, mensaje exacto R19.
  - **Ver fallar:** no hay `GET /tickets/{ticket_id}`.
  - **Código:** endpoint de lectura por UUID.

- [x] **T9. Listado de tickets** **[crítica]**
  - **R:** R14, R15, R17, R21, R22
  - **Deps:** T6
  - **Test:**
    - `GET /tickets` como `agent-1` sin datos → `200` y `[]`;
    - con N tickets → `200`, todos con solo las claves R21, del más reciente al más antiguo según creación (R17).
  - **Ver fallar:** no hay `GET /tickets` u orden incorrecto.
  - **Código:** listado completo ordenado por `created_at DESC` (columna interna del plan; no se expone en JSON).

- [x] **T10. Cierre de fase (calidad)**
  - **R:** — (constitución / plan: pytest + Ruff + Compose)
  - **Deps:** T3, T5, T7, T8, T9
  - **Test:** suite completa verde (R1–R22); humo contra Compose: crear + get + list con `agent-1`.
  - **Ver fallar:** Ruff o Compose rotos / humo ausente.
  - **Código:** ajustes de config, scripts o compose hasta pasar los tres gates.

## Cobertura R1–R22

| R | Tarea(s) |
| --- | --- |
| R1 | T2 |
| R2 | T3 |
| R3, R4, R5 | T4 |
| R6, R7 | T5 |
| R8, R11 | T6 |
| R9, R10, R16, R18, R20 | T7 |
| R12, R13 | T8 |
| R14, R15, R17 | T9 |
| R19 | T4, T5, T7, T8 (T3 verifica que R2 **no** usa R19) |
| R21, R22 | T6, T8, T9 (T5 usa las rutas R22) |

## Orden sugerido

```
T1 → T2 → T4 → T6 → T5
         └→ T3      ├→ T7
                    ├→ T8
                    └→ T9 → T10
```
