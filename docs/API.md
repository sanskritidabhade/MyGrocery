# API Reference

Base URL (local): `http://localhost:8000`
Interactive docs (OpenAPI/Swagger): `GET /docs` · ReDoc: `GET /redoc`

All request/response bodies are JSON. The schemas below mirror `app/schemas.py`.

---

## System

### `GET /`
Service metadata.
```json
{ "name": "SmartCart", "version": "0.1.0", "docs": "/docs" }
```

### `GET /health`
Readiness probe (used by the container `HEALTHCHECK`).
```json
{ "status": "ok", "app": "SmartCart", "environment": "development" }
```

---

## Catalog

### `GET /products`
List all catalog products.

### `POST /products`
Create a product. `409` if the name already exists.
```json
{ "name": "Olive Oil", "category": "pantry", "unit": "unit" }
```

### `GET /stores`
List all stores.

### `GET /deals`
List all persisted deals.

---

## Pantry

### `GET /pantry`
List pantry items (each embeds its product).

### `POST /pantry`
Add a pantry item. `404` if `product_id` is unknown.
```json
{ "product_id": 1, "quantity": 0.5, "daily_consumption_rate": 0.4 }
```

### `PATCH /pantry/{item_id}`
Partial update; any subset of `quantity`, `daily_consumption_rate`. `404` if not found.
```json
{ "quantity": 3.0 }
```

### `DELETE /pantry/{item_id}`
Remove an item. `204` on success, `404` if not found.

---

## Planning (the core)

### `GET /predictions/restock`
Items projected to run out within the horizon, **most urgent first**.

Query params (optional): `horizon_days` (1–90), `cycle_days` (1–180).

```json
[
  { "product_id": 4, "product_name": "Bananas (lb)", "days_remaining": 0.5, "quantity_needed": 14.0, "unit": "unit" }
]
```

### `GET /plan`
Forecast needs and return the cost-optimal shopping plan.

Query params (all optional; fall back to server defaults):

| Param | Range | Meaning |
|---|---|---|
| `travel_penalty` | ≥ 0 | Cost (in price units) of one store stop. Higher ⇒ fewer stops. |
| `horizon_days` | 1–90 | Flag items running out within this many days. |
| `cycle_days` | 1–180 | Buy enough to cover this many days. |

```json
{
  "line_items": [
    { "product_id": 1, "product_name": "Milk 2%", "store_id": 2, "store_name": "ValueGrocer",
      "unit_price": 2.89, "quantity": 6.0, "subtotal": 17.34 }
  ],
  "stores_visited": ["CornerBodega", "ValueGrocer"],
  "num_stops": 2,
  "items_cost": 93.92,
  "travel_penalty": 6.0,
  "total_cost": 105.92,
  "unavailable": [],
  "strategy": "exact"
}
```

- `strategy` is `"exact"`, `"greedy"`, or `"none"` (nothing to buy).
- `unavailable` lists needed products with no deal at any store — surfaced, not
  silently dropped.
- `total_cost = items_cost + travel_penalty × num_stops`.
