def test_register_creates_user_without_exposing_password(client):
    res = client.post("/api/auth/register", json={"name": "A", "email": "a@x.com", "password": "secret123"})
    assert res.status_code == 201
    assert res.json()["role"] == "user" and "password" not in str(res.json())


def test_duplicate_email_rejected(client):
    body = {"name": "A", "email": "a@x.com", "password": "secret123"}
    client.post("/api/auth/register", json=body)
    assert client.post("/api/auth/register", json=body).status_code == 409


def test_register_validates_input(client):
    res = client.post("/api/auth/register", json={"name": "A", "email": "nope", "password": "x"})
    assert res.status_code == 422


def test_login_returns_jwt(client, user):
    res = client.post("/api/auth/login", json={"email": "asha@example.com", "password": "secret123"})
    assert res.status_code == 200 and res.json()["access_token"] and res.json()["user"]["name"] == "Asha"


def test_login_wrong_password(client, user):
    res = client.post("/api/auth/login", json={"email": "asha@example.com", "password": "wrong-pass"})
    assert res.status_code == 401
