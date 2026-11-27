#!/usr/bin/env python3
"""Reload synthetic FHIR seed data.

Default path uses the embedded in-process store (no Docker).
If FHIR_BASE_URL points at an HTTP FHIR server, resources are PUTed there instead.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
SEED_PATH = ROOT / "data" / "seed_fhir.json"
FHIR_BASE = os.getenv("FHIR_BASE_URL", "embedded")


def seed_embedded() -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from app.fhir_store import get_fhir_store

    store = get_fhir_store()
    store.reload()
    patients = len(store.resources.get("Patient", {}))
    print(f"Embedded FHIR store reloaded from {SEED_PATH} ({patients} patients).")


def wait_for_fhir(base: str, timeout: int = 120) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            r = httpx.get(f"{base}/metadata", timeout=5.0)
            if r.status_code == 200:
                print("FHIR server is ready.")
                return
        except httpx.HTTPError:
            pass
        print("Waiting for FHIR server...")
        time.sleep(3)
    raise SystemExit("Timed out waiting for FHIR at " + base)


def put_resource(client: httpx.Client, resource: dict) -> None:
    rtype = resource["resourceType"]
    rid = resource["id"]
    response = client.put(f"/{rtype}/{rid}", json=resource)
    if response.status_code not in (200, 201):
        raise RuntimeError(f"Failed to seed {rtype}/{rid}: {response.status_code} {response.text}")
    print(f"Seeded {rtype}/{rid}")


def seed_http(base: str) -> None:
    wait_for_fhir(base)
    payload = json.loads(SEED_PATH.read_text())
    with httpx.Client(base_url=base, timeout=30.0) as client:
        for patient in payload["patients"]:
            put_resource(client, patient["resource"])
            for resource in patient.get("conditions", []):
                put_resource(client, resource)
            for resource in patient.get("allergies", []):
                put_resource(client, resource)
            for resource in patient.get("medications", []):
                put_resource(client, resource)
    print("HTTP FHIR seed complete.")


def main() -> None:
    if FHIR_BASE in {"", "embedded", "local", "inprocess"}:
        seed_embedded()
    else:
        seed_http(FHIR_BASE.rstrip("/"))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(exc, file=sys.stderr)
        raise SystemExit(1)
