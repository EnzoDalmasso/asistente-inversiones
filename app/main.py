from datetime import date
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Query

from app.consultas import (
    buscar_usuario_por_email,
    calcular_total,
    listar_inversiones,
    listar_movimientos,
    resumen_admin,
)
from app.db import conectar
from app.dependencias import solo_admin, usuario_actual
from app.modelo import ModeloError, elegir_consulta
from app.redaccion import redactar
from app.schemas import (
    Inversion,
    LoginEntrada,
    PaginaMovimientos,
    PreguntaEntrada,
    ResumenAdmin,
    RespuestaPregunta,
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

@app.post("/preguntar", response_model=RespuestaPregunta)
def preguntar(
    datos: PreguntaEntrada,
    usuario: Annotated[dict, Depends(usuario_actual)],
):
    try:
        consulta = elegir_consulta(datos.pregunta)
    except ModeloError:
        raise HTTPException(status_code=503, detail="El asistente no está disponible")

    if consulta.consulta == "no_respondible":
        return {
            "respondida": False,
            "respuesta": "No puedo responder eso. Preguntame por tus compras, ventas o rentas.",
        }

    with conectar() as conn:
        total = calcular_total(conn, usuario["id"], consulta)
    return {"respondida": True, "respuesta": redactar(consulta, total), "total": total}