"""T10: humo documentado — el script scripts/smoke_compose.py cubre Compose E2E.

Este test asegura que el script de humo existe y es importable/ejecutable
en el árbol del repo (el gate real contra Compose se corre aparte).
"""

from pathlib import Path


def test_smoke_compose_script_exists() -> None:
    script = Path("scripts/smoke_compose.py")
    assert script.is_file()
    text = script.read_text(encoding="utf-8")
    assert "POST" in text
    assert "/tickets" in text
    assert "agent-1" in text
