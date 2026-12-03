"""FastAPI application entrypoint."""

from fastapi import FastAPI

from app.tickets import router as tickets_router

app = FastAPI(title="Mesa de Ayuda")
app.include_router(tickets_router)
