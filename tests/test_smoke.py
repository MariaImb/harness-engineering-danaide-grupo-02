"""Smoke test: the FastAPI app must be importable."""

from fastapi import FastAPI


def test_app_is_fastapi_instance() -> None:
    from app.main import app

    assert isinstance(app, FastAPI)
