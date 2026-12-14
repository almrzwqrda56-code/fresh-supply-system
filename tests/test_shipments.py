from datetime import datetime, timedelta


def create_product(client, auth_headers, quantity=10):
    return client.post(
        "/api/inventory/products",
        json={
            "sku": "VEG-001",
            "name": "خس",
            "category": "خضروات",
            "quantity": quantity,
            "max_temperature": 4,
            "expiry_date": (datetime.utcnow() + timedelta(days=5)).isoformat(),
        },
        headers=auth_headers,
    ).json()


def test_create_and_track_shipment(client, auth_headers):
    product = create_product(client, auth_headers)
    response = client.post(
        "/api/shipments",
        json={"product_id": product["id"], "quantity": 3, "destination": "مركز الرياض"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    shipment = response.json()
    assert shipment["status"] == "created"
    tracked = client.get(
        f"/api/shipments/{shipment['tracking_number']}", headers=auth_headers
    )
    assert tracked.status_code == 200
    assert tracked.json()["tracking_number"] == shipment["tracking_number"]
    assert client.get("/api/inventory/products", headers=auth_headers).json()[0]["quantity"] == 7


def test_shipment_cannot_exceed_available_stock(client, auth_headers):
    product = create_product(client, auth_headers, quantity=2)
    response = client.post(
        "/api/shipments",
        json={"product_id": product["id"], "quantity": 3, "destination": "جدة"},
        headers=auth_headers,
    )
    assert response.status_code == 400


def test_shipment_status_must_follow_workflow(client, auth_headers):
    product = create_product(client, auth_headers)
    shipment = client.post(
        "/api/shipments",
        json={"product_id": product["id"], "quantity": 1, "destination": "الدمام"},
        headers=auth_headers,
    ).json()
    response = client.patch(
        f"/api/shipments/{shipment['tracking_number']}/status",
        json={"status": "delivered"},
        headers=auth_headers,
    )
    assert response.status_code == 409


def test_cancelling_shipment_restores_inventory(client, auth_headers):
    product = create_product(client, auth_headers, quantity=10)
    shipment = client.post(
        "/api/shipments",
        json={"product_id": product["id"], "quantity": 3, "destination": "مكة"},
        headers=auth_headers,
    ).json()

    response = client.patch(
        f"/api/shipments/{shipment['tracking_number']}/status",
        json={"status": "cancelled"},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    products = client.get("/api/inventory/products", headers=auth_headers).json()
    assert products[0]["quantity"] == 10


def test_viewer_cannot_register_inventory(client):
    client.post(
        "/api/auth/register",
        json={"username": "reader", "password": "secure-pass-123", "role": "viewer"},
    )
    token = client.post(
        "/api/auth/login",
        json={"username": "reader", "password": "secure-pass-123"},
    ).json()["access_token"]
    response = client.post(
        "/api/inventory/products",
        json={
            "sku": "R-1",
            "name": "منتج",
            "category": "عام",
            "quantity": 1,
            "max_temperature": 4,
            "expiry_date": (datetime.utcnow() + timedelta(days=2)).isoformat(),
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403
