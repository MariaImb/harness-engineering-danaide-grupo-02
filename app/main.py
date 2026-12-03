"""FastAPI application entrypoint."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.tickets import router as tickets_router

INVALID_DATA_MESSAGE = (
    "Revisá los datos del ticket: hay información faltante o incorrecta."
)

app = FastAPI(title="Mesa de Ayuda")
app.include_router(tickets_router)


@app.exception_handler(RequestValidationError)
async def invalid_data_handler(
    _request: Request, _exc: RequestValidationError
) -> JSONResponse:
    """Map body/schema validation failures to R19 invalid_data (R9, R10, R16, R18, R19)."""
    return JSONResponse(
        status_code=422,
        content={
            "detail": {
                "cause": "invalid_data",
                "message": INVALID_DATA_MESSAGE,
            }
        },
    )
