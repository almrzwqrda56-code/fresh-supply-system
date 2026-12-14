def test_duplicate_registration_is_rejected(client):
    payload = {"username": "same-user", "password": "secure-pass-123"}
    assert client.post("/api/auth/register", json=payload).status_code == 201

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 409


def test_login_rejects_incorrect_password(client):
    client.post(
        "/api/auth/register",
        json={"username": "login-user", "password": "secure-pass-123"},
    )

    response = client.post(
        "/api/auth/login",
        json={"username": "login-user", "password": "incorrect-pass"},
    )

    assert response.status_code == 401
