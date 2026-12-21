# Plan 002 — SLA por prioridad

## Enfoque

Calcular los dos vencimientos una sola vez, al crear el ticket, con una función pura de horas hábiles, y guardarlos como columnas del ticket. Consultar y listar solo los leen. El comportamiento (qué) está en [spec.md](./spec.md) (R1–R11); este plan fija el cómo sobre el stack de la constitución y lo que ya dejó el [plan 001](../001-tickets/plan.md).

## Decisiones por defecto (cómo)

| Decisión | Por qué | Alternativa descartada | R |
| --- | --- | --- | --- |
| Módulo `app/sla.py` con la tabla de plazos y una función pura `add_business_hours(start, hours)` | Toda la regla de horas hábiles se prueba con tests unitarios, sin base ni red | Calcular en SQL o dentro del endpoint | R1, R2, R5, R6 |
| Zona `America/Argentina/Buenos_Aires` con `zoneinfo`; se agrega `tzdata` a las dependencias | La imagen slim puede no traer la base de zonas horarias | Fijar un desfase `-03:00` a mano | R2, R8 |
| Dependencia `get_now()` en `app/clock.py` que devuelve el instante actual en UTC; los tests la reemplazan con `app.dependency_overrides` | Los ejemplos del spec necesitan un reloj fijo | `freezegun` (dependencia nueva) o pasar la hora en el pedido | R3, R4, R5 |
| `created_at` se asigna desde `get_now()` en la app (sigue el `server_default` para filas viejas) | Creación y vencimientos salen del mismo instante | Calcular desde el `now()` de la base | R3, R4 |
| Los vencimientos se truncan a segundos; `created_at` no se trunca | R8 pide segundos; truncar `created_at` rompería el orden del listado (R17 del spec 001) con dos tickets en el mismo segundo | Truncar todo | R8 |
| Columnas `first_response_due_at` y `resolution_due_at` (`timestamptz`, `NOT NULL`) en `tickets` | Se calculan una vez y no cambian | Calcularlas en cada lectura | R7, R10 |
| Migración `003`: agrega las columnas como nulas, completa las filas existentes con `app.sla` desde su `created_at`, y después pone `NOT NULL` | Los tickets viejos quedan con vencimiento sin parar el servicio | Borrar o dejar nulos los tickets viejos | R11 |
| La migración importa `app.sla` | Garantiza "las mismas reglas" de R11 hoy | Copiar la función dentro de la migración: más estable si la regla cambia, pero duplica código. Si la regla cambia en una fase futura, esa fase congela la copia | R11 |
| `TicketRead` suma los dos campos; se convierten a la zona de Buenos Aires antes de responder | Pydantic serializa `datetime` con desfase: `2027-01-04T11:00:00-03:00` | Devolver en UTC | R7, R8 |
| `TicketCreate` no cambia: `extra="forbid"` ya rechaza campos de más | R9 sale gratis; solo hace falta el test | Validador específico | R9 |

## Contrato HTTP

Las rutas, los códigos y el formato de error son los del [plan 001](../001-tickets/plan.md#contrato-http). Cambia solo el cuerpo del ticket:

| Operación | Ruta | Cambio | R |
| --- | --- | --- | --- |
| Crear un ticket | `POST /tickets` | `201` con el ticket y sus dos vencimientos | R3, R4, R7 |
| Consultar un ticket | `GET /tickets/{ticket_id}` | `200` con el ticket y sus dos vencimientos | R7, R10 |
| Listar los tickets | `GET /tickets` | cada elemento con sus dos vencimientos | R7 |

Ejemplo de ticket:

```json
{
  "id": "6f1c…",
  "client": "Acme Sintética",
  "category": "Accesos",
  "priority": "urgente",
  "description": "No puede ingresar",
  "first_response_due_at": "2027-01-04T11:00:00-03:00",
  "resolution_due_at": "2027-01-04T14:00:00-03:00"
}
```

Mandar `first_response_due_at` o `resolution_due_at` al crear → `422`, `cause` `invalid_data` (R9).

## Validación

La fase cierra cuando:

1. `pytest` pasa (R1–R11 de este spec y R1–R22 del spec 001).
2. `ruff check` pasa.
3. `docker compose up` levanta API + PostgreSQL, la migración `003` corre sobre una base con tickets, y un agente crea y consulta un ticket con sus vencimientos.
