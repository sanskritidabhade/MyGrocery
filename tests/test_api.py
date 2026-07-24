"""Integration tests for the HTTP API."""

from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session


def test_health(client: TestClient):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_seeded_catalog_is_exposed(seeded_db: Session, client: TestClient):
    stores = client.get("/stores").json()
    products = client.get("/products").json()
    deals = client.get("/deals").json()
    assert len(stores) == 4
    assert any(p["name"] == "Milk 2%" for p in products)
    assert len(deals) > 0


def test_pantry_crud_flow(seeded_db: Session, client: TestClient):
    product_id = client.get("/products").json()[0]["id"]

    created = client.post(
        "/pantry",
        json={"product_id": product_id, "quantity": 1.0, "daily_consumption_rate": 0.5},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    updated = client.patch(f"/pantry/{item_id}", json={"quantity": 5.0})
    assert updated.status_code == 200
    assert updated.json()["quantity"] == 5.0

    assert client.delete(f"/pantry/{item_id}").status_code == 204
    assert client.get("/pantry").json() == []


def test_add_pantry_item_unknown_product_404(seeded_db: Session, client: TestClient):
    resp = client.post(
        "/pantry",
        json={"product_id": 99999, "quantity": 1, "daily_consumption_rate": 1},
    )
    assert resp.status_code == 404


def test_restock_prediction_flags_low_item(seeded_db: Session, client: TestClient):
    product = next(p for p in client.get("/products").json() if p["name"] == "Milk 2%")
    client.post(
        "/pantry",
        json={"product_id": product["id"], "quantity": 0.5, "daily_consumption_rate": 1.0},
    )
    needs = client.get("/predictions/restock").json()
    assert any(n["product_name"] == "Milk 2%" for n in needs)


def test_plan_endpoint_end_to_end(seeded_db: Session, client: TestClient):
    products = {p["name"]: p["id"] for p in client.get("/products").json()}
    # Two nearly-empty staples -> both flagged and planned.
    client.post(
        "/pantry",
        json={"product_id": products["Milk 2%"], "quantity": 0.2, "daily_consumption_rate": 1.0},
    )
    client.post(
        "/pantry",
        json={"product_id": products["Coffee"], "quantity": 0.2, "daily_consumption_rate": 1.0},
    )

    plan = client.get("/plan").json()
    planned = {li["product_name"] for li in plan["line_items"]}
    assert {"Milk 2%", "Coffee"} <= planned
    assert plan["total_cost"] > 0
    assert plan["num_stops"] == len(plan["stores_visited"])
    assert plan["strategy"] in {"exact", "greedy"}


def test_plan_penalty_changes_stop_count(seeded_db: Session, client: TestClient):
    products = {p["name"]: p["id"] for p in client.get("/products").json()}
    for name in ("Milk 2%", "Coffee", "Rice (5lb)", "Bananas (lb)"):
        client.post(
            "/pantry",
            json={"product_id": products[name], "quantity": 0.2, "daily_consumption_rate": 1.0},
        )

    cheap_stops = client.get("/plan", params={"travel_penalty": 0}).json()["num_stops"]
    consolidated = client.get("/plan", params={"travel_penalty": 100}).json()["num_stops"]
    # A high penalty never increases stop count, and drives it to the minimum
    # feasible. No single store in the mock city stocks all four items, so the
    # true minimum is 2 stops.
    assert consolidated <= cheap_stops
    assert consolidated == 2
