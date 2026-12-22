import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.seed import PASSWORD_DEMO, cargar


@pytest.fixture(scope="session", autouse=True)
def datos_de_prueba():
    cargar()


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


def _headers(client: TestClient, email: str) -> dict[str, str]:
    respuesta = client.post("/login", json={"email": email, "password": PASSWORD_DEMO})
    return {"Authorization": f"Bearer {respuesta.json()['access_token']}"}


@pytest.fixture(scope="session")
def headers_ana(client):
    return _headers(client, "ana@ejemplo.com")


@pytest.fixture(scope="session")
def headers_bruno(client):
    return _headers(client, "bruno@ejemplo.com")


@pytest.fixture(scope="session")
def headers_admin(client):
    return _headers(client, "admin@ejemplo.com")