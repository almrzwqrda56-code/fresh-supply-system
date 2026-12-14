def test_registration_defaults_to_read_only_viewer(client):
    response = client.post(
        "/api/auth/register",
        json={"username": "new-reader", "password": "secure-pass-123"},
    )

    assert response.status_code == 201
    assert response.json()["role"] == "viewer"


def test_elevated_registration_requires_admin_key(client, monkeypatch):
    monkeypatch.setattr("routers.auth.ADMIN_REGISTRATION_KEY", "test-admin-key")

    response = client.post(
        "/api/auth/register",
        json={
            "username": "warehouse-user",
            "password": "secure-pass-123",
            "role": "warehouse",
        },
    )

    assert response.status_code == 403


def test_elevated_registration_accepts_admin_key(client, monkeypatch):
    monkeypatch.setattr("routers.auth.ADMIN_REGISTRATION_KEY", "test-admin-key")

    response = client.post(
        "/api/auth/register",
        json={
            "username": "warehouse-user",
            "password": "secure-pass-123",
            "role": "warehouse",
        },
        headers={"X-Admin-Key": "test-admin-key"},
    )

    assert response.status_code == 201
    assert response.json()["role"] == "warehouse"
