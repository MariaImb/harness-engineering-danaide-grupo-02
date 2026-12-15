# Checklist de harness seguro

Los controles que el harness del grupo hace cumplir, y dónde está cada uno. Es la plantilla del
enunciado del TFI (§3.2): la completa el grupo, y puede sumar filas.

La columna **Dónde está** apunta a algo concreto del repo: un archivo, un hook, un paso del pipeline,
una configuración del fork. Si un control solo está escrito en el `AGENTS.md`, es una instrucción:
decirlo así en «Cómo lo resolvemos».

«Cómo lo resolvemos» empieza con la capa del control: regla, hook, gate, persona o configuración. Los
hooks solo actúan sobre el agente en el editor que lee `.cursor/hooks.json`.

| Control | Cómo lo resolvemos | Dónde está |
|---|---|---|
| Contexto que ve el agente | **Hook + ignore.** El ignore saca los secretos del índice y el hook niega su lectura; falla cerrado. **Pendiente (Juan Pablo Spiatta):** cubrir otras herramientas de agente, que no leen `.cursor/`. | `.cursorignore`, `.cursor/hooks/contexto.py` |
| Secretos fuera del repo | **Gate + hook.** gitleaks revisa toda la historia de la rama en cada PR; `.env` está ignorado y el hook frena los comandos que lo tocan. **Pendiente (Juan Pablo Spiatta):** frenar una clave antes del commit; hoy se detecta recién en el PR. | Job `secretos` de `.github/workflows/gates.yml`, `.gitignore`, `.cursor/hooks/comandos.py` |
| Datos personales y redacción | **Solo instrucción (regla).** La constitución pide datos sintéticos y el seed los usa, pero ningún hook ni gate lo comprueba. **Pendiente (Juan Pablo Spiatta):** definir la redacción de datos personales en los logs. | «Seguridad y datos» de `constitution.md`, `alembic/versions/001_create_users.py` |
| Aislamiento de repositorio y entorno | **Configuración.** Fork propio del grupo; la API y la base corren en contenedores locales con datos sintéticos. **Pendiente (Juan Pablo Spiatta):** aislar al agente, que hoy corre en la máquina de cada persona. | Fork `harness-engineering-danaide-grupo-02`, `docker-compose.yml` |
| Niveles de permiso del agente | **Hook.** Tres carriles en la terminal: nunca (push a `main`, forzado, `rm -rf`), con OK (cualquier otro push) y solo (el resto). El hook propio frena commits fuera de la rama de una fase; falla abierto. **Pendiente (Juan Pablo Spiatta):** revisar los permisos de los MCP que use cada persona. | `.cursor/hooks/comandos.py`, `.cursor/hooks/rama_fase.py` |
| Revisión humana antes del merge | **Persona.** Otro integrante revisa cada PR; hoy es un acuerdo y GitHub no lo exige. **Pendiente (Juan Pablo Spiatta, con quien administra el fork):** proteger `main` con una aprobación obligatoria. | «Forma de trabajo» de `constitution.md`, PR #4 del fork |
| Hooks y gates en CI | **Hook + gate.** Cuatro hooks en la máquina y cuatro checks en cada PR, que también prueban los hooks. **Pendiente (Juan Pablo Spiatta, con quien administra el fork):** hacer obligatorios los checks; hoy un rojo avisa, pero no bloquea el merge. | `.cursor/hooks.json`, `.github/workflows/gates.yml` |
| Eval de la calidad del trabajo del agente | **Gate.** Rúbrica determinista de 0 a 100 sobre cada spec, con umbral 70. Mide forma; el sentido lo mira quien revisa. MDA-1 saca 80: tiene 22 criterios y el máximo es 12. | `evals/eval_spec.py`, job `eval-spec` de `.github/workflows/gates.yml` |

La lente de la ISO/IEC 42001 ayuda a ordenar los controles. El checklist es de buenas prácticas:
queda fuera la política de IA o la auditoría.
