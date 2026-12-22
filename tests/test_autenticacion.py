from datetime import datetime, timedelta, timezone

import jwt

from app.config import settings


def _token(secreto: str, rol: str, minutos: int) -> str:
    datos = {
        "sub": "1",
        "rol": rol,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=minutos),
    }
    return jwt.encode(datos, secreto, algorithm="HS256")


def test_login_con_clave_incorrecta_da_401(client):
    respuesta = client.post("/login", json={"email": "ana@ejemplo.com", "password": "mala"})

    assert respuesta.status_code == 401


def test_sin_token_da_401(client):
    assert client.get("/inversiones").status_code == 401


def test_token_invalido_da_401(client):
    respuesta = client.get("/inversiones", headers={"Authorization": "Bearer abc.def.ghi"})

    assert respuesta.status_code == 401


def test_token_firmado_con_otra_clave_da_401(client):
    falso = _token("x" * 40, rol="admin", minutos=5)

    respuesta = client.get("/admin/resumen", headers={"Authorization": f"Bearer {falso}"})

    assert respuesta.status_code == 401


def test_token_vencido_da_401(client):
    vencido = _token(settings.jwt_secret, rol="cliente", minutos=-1)

    respuesta = client.get("/inversiones", headers={"Authorization": f"Bearer {vencido}"})

    assert respuesta.status_code == 401


def test_cliente_no_entra_a_admin_da_403(client, headers_ana):
    assert client.get("/admin/resumen", headers=headers_ana).status_code == 403


def test_admin_ve_el_resumen(client, headers_admin):
    respuesta = client.get("/admin/resumen", headers=headers_admin)

    assert respuesta.status_code == 200
    assert respuesta.json() == {"clientes": 2, "inversiones": 5, "movimientos": 11}