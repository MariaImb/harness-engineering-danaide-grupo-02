"""Auth dependency: resolve caller from X-User-Id (R3–R5, R19)."""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User

MISSING_CREDENTIALS_MESSAGE = (
    "No pudimos identificarte. Volvé a iniciar sesión e intentá de nuevo."
)
UNKNOWN_USER_MESSAGE = (
    "No reconocemos tu usuario. Pedile acceso a quien administra el sistema."
)
FORBIDDEN_ROLE_MESSAGE = "Tu usuario no puede crear ni consultar tickets."


def get_current_user(
    db: Annotated[Session, Depends(get_db)],
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
) -> User:
    """Identify the caller by X-User-Id and load their seeded role."""
    if not x_user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "cause": "missing_credentials",
                "message": MISSING_CREDENTIALS_MESSAGE,
            },
        )

    user = db.scalar(select(User).where(User.id == x_user_id))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "cause": "unknown_user",
                "message": UNKNOWN_USER_MESSAGE,
            },
        )

    return user


def require_agent(
    user: Annotated[User, Depends(get_current_user)],
) -> User:
    """Allow only role agente on ticket operations (R6, R7)."""
    if user.role != "agente":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "cause": "forbidden_role",
                "message": FORBIDDEN_ROLE_MESSAGE,
            },
        )
    return user
