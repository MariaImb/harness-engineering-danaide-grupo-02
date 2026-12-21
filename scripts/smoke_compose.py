"""Humo contra Compose: crear + get + list con agent-1 (T10)."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

BASE_URL = os.getenv("SMOKE_BASE_URL", "http://localhost:8000").rstrip("/")
HEADERS = {
    "Content-Type": "application/json",
    "X-User-Id": "agent-1",
}


def _request(method: str, path: str, body: dict | None = None) -> tuple[int, object]:
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE_URL}{path}",
        data=data,
        headers=HEADERS,
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        payload = json.loads(raw) if raw else None
        return exc.code, payload


def main() -> int:
    payload = {
        "client": "smoke-client",
        "category": "smoke",
        "priority": "baja",
        "description": "humo compose T10",
    }

    status, created = _request("POST", "/tickets", payload)
    if status != 201 or not isinstance(created, dict):
        print(f"CREATE failed: {status} {created}", file=sys.stderr)
        return 1
    ticket_id = created.get("id")
    if not ticket_id:
        print(f"CREATE missing id: {created}", file=sys.stderr)
        return 1
    print(f"CREATE ok id={ticket_id}")

    due_fields = ("first_response_due_at", "resolution_due_at")
    if not all(str(created.get(field, "")).endswith("-03:00") for field in due_fields):
        print(f"CREATE missing SLA due dates (MDA-4): {created}", file=sys.stderr)
        return 1
    print(f"SLA ok {created['first_response_due_at']} / {created['resolution_due_at']}")

    status, fetched = _request("GET", f"/tickets/{ticket_id}")
    if status != 200 or not isinstance(fetched, dict) or fetched.get("id") != ticket_id:
        print(f"GET failed: {status} {fetched}", file=sys.stderr)
        return 1
    if any(fetched.get(field) != created[field] for field in due_fields):
        print(f"GET SLA due dates differ from CREATE: {fetched}", file=sys.stderr)
        return 1
    print("GET ok")

    status, listed = _request("GET", "/tickets")
    if status != 200 or not isinstance(listed, list):
        print(f"LIST failed: {status} {listed}", file=sys.stderr)
        return 1
    if not any(isinstance(item, dict) and item.get("id") == ticket_id for item in listed):
        print(f"LIST missing created ticket: {listed}", file=sys.stderr)
        return 1
    print(f"LIST ok count={len(listed)}")
    print("smoke compose OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
