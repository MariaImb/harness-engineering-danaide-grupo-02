"""Hook beforeShellExecution de Cursor: una rama por fase (el hook propio del grupo).

Frena un git commit del agente si la rama no lleva la clave de una historia (MDA-n-...). La regla
sale de «Forma de trabajo» en constitution.md. EXCEPCIONES lista las ramas sin historia acordadas.

Recibe el evento como JSON por stdin ({"command": ..., "cwd": ...}) y responde JSON por stdout.
Ante un error propio deja pasar (falla abierto): es un freno de equipo, no un control de seguridad.
Un commit en la rama equivocada se corrige, y el push a main ya lo frena comandos.py.
"""
import json
import re
import subprocess
import sys

EXCEPCIONES = {"gates"}
RAMA_DE_FASE = re.compile(r"MDA-\d+-\S+", re.I)
COMMIT = re.compile(r"\bgit(?:\s+(?:-[Cc]\s+\S+|-\S+))*\s+commit(?![\w-])")
# Si el mismo comando cambia de rama antes del commit, vale la rama de destino.
CAMBIO_DE_RAMA = re.compile(
    r"\bgit\s+(?:switch\s+(?:(?:-c|-C|--create)\s+)?|checkout\s+-[bB]\s+)([^\s;&|-][^\s;&|]*)")


def responder(permiso, usuario="", agente=""):
    salida = {"permission": permiso}
    if usuario:
        salida["user_message"] = usuario
    if agente:
        salida["agent_message"] = agente
    print(json.dumps(salida))
    sys.exit(0)


def rama_actual(cwd):
    # symbolic-ref también responde en un repo sin commits; con HEAD suelto falla y queda "HEAD".
    for orden in (["symbolic-ref", "--short", "-q", "HEAD"], ["rev-parse", "--abbrev-ref", "HEAD"]):
        resultado = subprocess.run(["git", *orden], capture_output=True, text=True, cwd=cwd or None)
        if resultado.returncode == 0:
            return resultado.stdout.strip()
    return ""


def decidir(comando, rama=""):
    """Devuelve (permiso, motivo). Separada de main para poder testearla."""
    commit = COMMIT.search(comando)
    if not commit:
        return "allow", ""
    cambios = CAMBIO_DE_RAMA.findall(comando[:commit.start()])
    if cambios:
        rama = cambios[-1].strip("\"'")
    if not rama or rama in EXCEPCIONES or RAMA_DE_FASE.fullmatch(rama):
        return "allow", ""
    return "deny", f"la rama '{rama}' no lleva la clave de una historia (MDA-n-...)"


def main():
    evento = json.loads(sys.stdin.read() or "{}")
    comando = evento.get("command", "")
    rama = rama_actual(evento.get("cwd")) if COMMIT.search(comando) else ""
    permiso, motivo = decidir(comando, rama)
    if permiso == "deny":
        responder("deny", f"Hook rama_fase: commit frenado, {motivo}.",
                  f"No commitees acá: {motivo}. Creá la rama de la fase con "
                  "`git switch -c MDA-n-<tema>`; si no sabés qué historia es, preguntale al equipo.")
    responder("allow")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:  # falla abierto
        responder("allow")
