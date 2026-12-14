from datetime import datetime, timedelta


def product_payload(**overrides):
    payload = {
        "sku": "FRUIT-001",
        "name": "تفاح طازج",
        "category": "فاكهة",
        "quantity": 20,
        "max_temperature": 5.0,
        "expiry_date": (datetime.utcnow() + timedelta(days=10)).isoformat(),
    }
    return payload | overrides


def test_register_product_and_list(client, auth_headers):
    response = client.post(
        "/api/inventory/products",
        json=product_payload(),
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["sku"] == "FRUIT-001"
    assert len(client.get("/api/inventory/products", headers=auth_headers).json()) == 1


def test_duplicate_sku_is_rejected(client, auth_headers):
    client.post("/api/inventory/products", json=product_payload(), headers=auth_headers)
    response = client.post("/api/inventory/products", json=product_payload(), headers=auth_headers)
    assert response.status_code == 400
    assert "مسجل مسبقًا" in response.json()["detail"]


def test_temperature_limit_creates_alert_audit(client, auth_headers):
    product = client.post(
        "/api/inventory/products", json=product_payload(), headers=auth_headers
    ).json()
    response = client.post(
        f"/api/inventory/products/{product['id']}/temperature-audits",
        json={"current_temp": 8},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "ALERT"
    report = client.get("/api/inventory/damage-report", headers=auth_headers).json()
    assert len(report["temperature_alerts"]) == 1


def test_invalid_product_quantity_is_rejected(client, auth_headers):
    response = client.post(
        "/api/inventory/products",
        json=product_payload(quantity=-1),
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_missing_product_temperature_audit_returns_404(client, auth_headers):
    response = client.post(
        "/api/inventory/products/999/temperature-audits",
        json={"current_temp": 4},
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_inventory_write_requires_login(client):
    response = client.post("/api/inventory/products", json=product_payload())
    assert response.status_code == 401
