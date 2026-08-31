import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app import models  # noqa: F401 - registra los modelos en Base.metadata


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # una única conexión compartida para toda la BD en memoria
    )

    # SQLite no autoincrementa BigInteger de forma nativa (solo lo hace con
    # INTEGER PRIMARY KEY); lo forzamos únicamente para los tests, ya que en
    # producción se usa PostgreSQL con BIGSERIAL de forma nativa.
    from sqlalchemy import BigInteger
    from sqlalchemy.ext.compiler import compiles

    @compiles(BigInteger, "sqlite")
    def _bigint_as_integer(element, compiler, **kw):
        return "INTEGER"

    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def usuario_autenticado(client):
    """Registra un usuario y devuelve (client, headers_auth)."""
    r = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "password123", "nombre": "Manuel"},
    )
    assert r.status_code == 201
    token = r.json()["access_token"]
    return client, {"Authorization": f"Bearer {token}"}
