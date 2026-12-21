# Backlog

Fases en orden de implementación. Una por historia. El detalle va después en `specs/NNN-<tema>/spec.md`.

- [x] **MDA-1.** Crear y consultar tickets.
  Listo cuando un agente puede crear un ticket (cliente, categoría, prioridad y descripción) y consultarlo.

- [ ] **MDA-4.** SLA por prioridad: vencimientos de primera respuesta y de resolución.
  Listo cuando cada prioridad tiene un vencimiento de primera respuesta y otro de resolución, calculados sobre el ticket.

- [ ] **MDA-5.** Escalar de nivel (1, 2 y 3).
  Listo cuando un agente puede escalar un ticket entre los niveles 1, 2 y 3.

- [ ] **MDA-6.** SLA vencido: marcar el ticket y escalarlo.
  Listo cuando un SLA vencido deja el ticket marcado y lo escala de nivel.
  El vencimiento se evalúa al consultar o listar tickets, sin job periódico.

## Diferidas

- [ ] **MDA-2.** Asignar y responder tickets.
  Diferida: MDA-6 no la necesita. Al entrar, su spec define que responder detiene el SLA de primera respuesta.

- [ ] **MDA-3.** Cerrar tickets.
  Diferida: MDA-6 no la necesita. Al entrar, su spec define que cerrar detiene el SLA de resolución y que un ticket cerrado no se escala.

- [ ] **MDA-7.** Reportes para operaciones: abiertos por nivel y cumplimiento de SLA.
  Diferida: consume los datos de MDA-4, MDA-5 y MDA-6, y no hace falta para llegar a MDA-6.
