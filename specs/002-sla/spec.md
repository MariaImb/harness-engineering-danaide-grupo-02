# Spec 002 — SLA por prioridad

Fase [MDA-4 — SLA por prioridad: vencimientos de primera respuesta y de resolución](../backlog.md).

## Contexto

Cada ticket tiene dos compromisos: cuándo tiene que recibir la primera respuesta y cuándo tiene que quedar resuelto. Los dos dependen de la prioridad. Esta fase calcula esos dos vencimientos cuando se crea el ticket y los muestra junto con sus datos.

Los plazos se cuentan en horas hábiles: de lunes a viernes, de 9:00 a 18:00, hora de Buenos Aires. Sábados y domingos no cuentan. Los feriados no se tratan en esta fase.

Esta fase solo calcula y muestra los vencimientos. Decidir si un SLA está vencido, marcar el ticket y escalarlo es [MDA-6](../backlog.md). Que una respuesta o un cierre detengan el SLA lo definen [MDA-2](../backlog.md) y [MDA-3](../backlog.md).

Identidad, roles, causas de rechazo y el resto del ticket siguen como en el [spec 001](../001-tickets/spec.md). R7 amplía los campos que fijan R8, R12, R14 y R21 del spec 001: el ticket suma sus dos vencimientos. Las rutas y el formato están en [plan.md](./plan.md#contrato-http).

## Historias

- [MDA-4 — SLA por prioridad](../backlog.md). Listo cuando cada prioridad tiene un vencimiento de primera respuesta y otro de resolución, calculados sobre el ticket.
  - Como agente, quiero ver cuándo vence la primera respuesta y la resolución de un ticket para ordenar mi trabajo.

## Criterios

- **R1.** El sistema debe usar estos plazos, en horas hábiles, según la prioridad del ticket:

  | Prioridad | Primera respuesta | Resolución |
  | --- | --- | --- |
  | `urgente` | 1 | 4 |
  | `alta` | 4 | 24 |
  | `media` | 8 | 72 |
  | `baja` | 24 | 120 |

- **R2.** El sistema debe contar como horario hábil solo de lunes a viernes, desde las 9:00 inclusive hasta las 18:00 exclusive, en la hora de Buenos Aires. Sábados y domingos no son hábiles.

- **R3.** CUANDO un agente crea un ticket, el sistema debe calcular su vencimiento de primera respuesta sumando al instante de creación el plazo de primera respuesta de su prioridad, contando solo horas hábiles.

- **R4.** CUANDO un agente crea un ticket, el sistema debe calcular su vencimiento de resolución sumando al instante de creación el plazo de resolución de su prioridad, contando solo horas hábiles.

- **R5.** SI el ticket se crea fuera del horario hábil, ENTONCES el sistema debe empezar a contar desde el próximo inicio de horario hábil.

- **R6.** CUANDO el plazo no alcanza a cumplirse antes de las 18:00 de un día hábil, el sistema debe seguir contando desde las 9:00 del siguiente día hábil. SI el plazo se cumple justo a las 18:00, ENTONCES el vencimiento debe ser las 18:00 de ese día.

- **R7.** CUANDO un agente crea, consulta o lista tickets, el sistema debe devolver para cada ticket, además de los campos del spec 001, el vencimiento de primera respuesta como `first_response_due_at` y el de resolución como `resolution_due_at`.

- **R8.** El sistema debe expresar cada vencimiento como fecha y hora con segundos y con el desfase horario de Buenos Aires (`-03:00`), en formato ISO 8601.

- **R9.** SI la creación trae `first_response_due_at` o `resolution_due_at`, ENTONCES el sistema debe rechazarla por dato inválido, con la causa y el mensaje del spec 001, y no debe guardar el ticket.

- **R10.** CUANDO un agente consulta el mismo ticket más de una vez, el sistema debe devolver los mismos vencimientos que calculó al crearlo, sin recalcularlos.

- **R11.** CUANDO esta fase entra en funcionamiento, el sistema debe asignar a cada ticket que ya existía sus dos vencimientos, calculados desde su instante de creación con las mismas reglas.

## Ejemplos

Hora de Buenos Aires. El 4 de enero de 2027 es lunes.

| Creación | Prioridad | Primera respuesta | Resolución | Criterios |
| --- | --- | --- | --- | --- |
| lun 04/01 10:00 | `urgente` | lun 04/01 11:00 | lun 04/01 14:00 | R3, R4 |
| lun 04/01 17:30 | `urgente` | mar 05/01 09:30 | mar 05/01 12:30 | R6 |
| lun 04/01 18:00 | `urgente` | mar 05/01 10:00 | mar 05/01 13:00 | R2, R5 |
| vie 08/01 17:00 | `alta` | lun 11/01 12:00 | mié 13/01 14:00 | R2, R6 |
| sáb 09/01 11:00 | `media` | lun 11/01 17:00 | mié 20/01 18:00 | R5, R6 |
| lun 04/01 08:00 | `baja` | mié 06/01 15:00 | jue 21/01 12:00 | R5 |

## Fuera de alcance

- Feriados: solo sábados y domingos son no hábiles. Si hicieran falta, es una fase nueva del backlog.
- Decidir si un SLA está vencido, marcar el ticket y escalarlo: [MDA-6](../backlog.md).
- Que una respuesta detenga el SLA de primera respuesta: [MDA-2](../backlog.md).
- Que el cierre detenga el SLA de resolución: [MDA-3](../backlog.md).
- Cambiar la prioridad de un ticket y recalcular sus vencimientos: no existe esa operación.
- Mostrar el instante de creación del ticket.
- Reportes de cumplimiento de SLA: [MDA-7](../backlog.md).

## Preguntas abiertas

No quedan preguntas abiertas en esta fase. El grupo decidió horas hábiles (lunes a viernes de 9 a 18, hora de Buenos Aires, sin feriados) y los plazos de R1.
