def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_registro_y_login(client):
    r = client.post(
        "/auth/register",
        json={"email": "nuevo@example.com", "password": "password123", "nombre": "Ana"},
    )
    assert r.status_code == 201
    assert "access_token" in r.json()

    r = client.post("/auth/login", json={"email": "nuevo@example.com", "password": "password123"})
    assert r.status_code == 200

    r = client.post("/auth/login", json={"email": "nuevo@example.com", "password": "incorrecta"})
    assert r.status_code == 401


def test_registro_email_duplicado(client):
    datos = {"email": "dup@example.com", "password": "password123", "nombre": "X"}
    r1 = client.post("/auth/register", json=datos)
    assert r1.status_code == 201
    r2 = client.post("/auth/register", json=datos)
    assert r2.status_code == 409


def test_me_requiere_token(client):
    r = client.get("/auth/me")
    assert r.status_code == 401
