from datetime import date
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Query

from app.consultas import (
    buscar_usuario_por_email,
    listar_inversiones,
    listar_movimientos,
    resumen_admin,
)
from app.db import conectar
from app.dependencias import solo_admin, usuario_actual
from app.schemas import (
    Inversion,
    LoginEntrada,
    PaginaMovimientos,
    ResumenAdmin,
    TokenSalida,
)
from app.seguridad import crear_token, verificar_password

app = FastAPI(title="Asistente de inversiones")


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}


@app.post("/login", response_model=TokenSalida)
def login(datos: LoginEntrada):
    with conectar() as conn:
        usuario = buscar_usuario_por_email(conn, datos.email)
    if usuario is None or not verificar_password(datos.password, usuario["password_hash"]):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    return {"access_token": crear_token(usuario["id"], usuario["rol"])}


@app.get("/inversiones", response_model=list[Inversion])
def inversiones(usuario: Annotated[dict, Depends(usuario_actual)]):
    with conectar() as conn:
        return listar_inversiones(conn, usuario["id"])


@app.get("/movimientos", response_model=PaginaMovimientos)
def movimientos(
    usuario: Annotated[dict, Depends(usuario_actual)],
    tipo: Literal["compra", "venta", "renta"] | None = None,
    desde: date | None = None,
    hasta: date | None = None,
    pagina: Annotated[int, Query(ge=1)] = 1,
    por_pagina: Annotated[int, Query(ge=1, le=100)] = 20,
):
    if desde and hasta and desde > hasta:
        raise HTTPException(status_code=400, detail="'desde' no puede ser posterior a 'hasta'")
    with conectar() as conn:
        items, total = listar_movimientos(
            conn, usuario["id"], tipo, desde, hasta, pagina, por_pagina
        )
    return {"pagina": pagina, "por_pagina": por_pagina, "total": total, "items": items}


@app.get("/admin/resumen", response_model=ResumenAdmin)
def resumen(_: Annotated[dict, Depends(solo_admin)]):
    with conectar() as conn:
        return resumen_admin(conn)