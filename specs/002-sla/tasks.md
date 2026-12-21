# Tasks 002 — SLA por prioridad

Cada tarea: escribir el test → verlo fallar → escribir el código mínimo. Las críticas van marcadas **[crítica]**.

El qué está en [spec.md](./spec.md) (R1–R11). El cómo, en [plan.md](./plan.md).

El nombre de cada test empieza con `test_r<n>_`, el número del criterio que cubre: lo exige `gates/trazabilidad.py`. Los tests de esta fase van en archivos `tests/test_sla_*.py`.

> **Ojo con el gate.** `gates/trazabilidad.py` vincula por número, no por fase: los `test_r1_` … `test_r11_` del spec 001 ya "cubren" R1–R11 de este spec. El gate va a pasar aunque falte un test de MDA-4. La tabla de trazabilidad del PR tiene que nombrar el archivo `test_sla_*.py` de cada criterio, y quien revisa lo comprueba.

- [x] **T1. Horas hábiles (función pura)** **[crítica]**
  - **R:** R1, R2, R5, R6
  - **Deps:** ninguna
  - **Test:** `tests/test_sla_business_hours.py`, sin base:
    - tabla de plazos exacta para las cuatro prioridades (R1);
    - sábado, domingo, antes de las 9:00 y desde las 18:00 no cuentan; 9:00 sí (R2);
    - creación fuera de horario empieza en el próximo inicio hábil (R5);
    - cruce de día y de fin de semana; plazo que termina justo a las 18:00 vence 18:00 (R6);
    - las seis filas de la sección **Ejemplos** del spec, parametrizadas.
  - **Ver fallar:** no existe `app/sla.py`.
  - **Código:** `app/sla.py` con `SLA_HOURS` y `add_business_hours(start, hours)`; `tzdata` en `pyproject.toml`.

- [x] **T2. Reloj inyectable**
  - **R:** — (habilita T4–T6)
  - **Deps:** ninguna
  - **Test:** con `app.dependency_overrides[get_now]` fijo, la creación usa ese instante.
  - **Ver fallar:** no existe `app/clock.py`.
  - **Código:** `app/clock.py` con `get_now()`; `create_ticket` lo recibe por `Depends`.

- [x] **T3. Columnas y migración con relleno** **[crítica]**
  - **R:** R11
  - **Deps:** T1
  - **Test:** `tests/test_sla_migration.py`: con la base en la revisión `002`, insertar tickets con `created_at` conocidos; subir a `003`; cada ticket tiene los vencimientos que da `add_business_hours` y las columnas son `NOT NULL`.
  - **Ver fallar:** no existe la migración `003`.
  - **Código:** `alembic/versions/003_add_sla_due_dates.py` (agregar nulas → completar → `NOT NULL`); columnas en `app/models.py`.

- [x] **T4. Crear calcula y devuelve los vencimientos** **[crítica]**
  - **R:** R3, R4, R7, R8
  - **Deps:** T1, T2, T3
  - **Test:** `tests/test_sla_create.py`, con reloj fijo:
    - `POST /tickets` → `201` con `first_response_due_at` y `resolution_due_at` según las filas de **Ejemplos** (R3, R4, R7);
    - formato `YYYY-MM-DDTHH:MM:SS-03:00`, sin microsegundos (R8).
  - **Ver fallar:** el ticket no trae los campos.
  - **Código:** `create_ticket` asigna `created_at` y calcula los dos vencimientos; `TicketRead` y `_to_read` los suman en hora de Buenos Aires.

- [x] **T5. Consultar y listar devuelven lo guardado**
  - **R:** R7, R10
  - **Deps:** T4
  - **Test:** `tests/test_sla_read.py`:
    - `GET /tickets/{id}` y `GET /tickets` traen los dos vencimientos (R7);
    - consultar dos veces, con el reloj movido entre medio, devuelve los mismos valores (R10).
  - **Ver fallar:** el listado o la consulta no los traen, o se recalculan.
  - **Código:** solo lectura de columnas en `_to_read`.

- [x] **T6. No se aceptan vencimientos al crear**
  - **R:** R9
  - **Deps:** T4
  - **Test:** `tests/test_sla_create.py`: crear con `first_response_due_at` o con `resolution_due_at` → `422`, `cause=invalid_data`, mensaje exacto del spec 001, y el conteo de tickets no crece.
  - **Ver fallar:** si `TicketCreate` dejara de prohibir campos extra.
  - **Código:** ninguno esperado (`extra="forbid"` ya existe); el test lo deja fijado.

- [x] **T7. Cierre de fase (calidad)**
  - **R:** — (constitución / plan: pytest + Ruff + Compose)
  - **Deps:** T3, T4, T5, T6
  - **Test:** suite completa verde (spec 001 y spec 002); humo contra Compose: crear + consultar un ticket con vencimientos.
  - **Ver fallar:** Ruff, la migración o Compose rotos.
  - **Código:** ajustes de config o del humo; tachar MDA-4 en `specs/backlog.md` en el mismo PR.

## Cobertura R1–R11

| R | Tarea(s) | Archivo de test |
| --- | --- | --- |
| R1, R2, R5, R6 | T1 | `test_sla_business_hours.py` |
| R3, R4, R8 | T4 | `test_sla_create.py` |
| R7 | T4, T5 | `test_sla_create.py`, `test_sla_read.py` |
| R9 | T6 | `test_sla_create.py` |
| R10 | T5 | `test_sla_read.py` |
| R11 | T3 | `test_sla_migration.py` |

## Orden sugerido

```
T1 → T3 → T4 → T5
T2 ──────┘    └→ T6 → T7
```
