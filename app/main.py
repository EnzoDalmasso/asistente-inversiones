from datetime import date
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query

from app.consultas import listar_inversiones, listar_movimientos
from app.db import conectar
from app.schemas import Inversion, PaginaMovimientos

app = FastAPI(title="Asistente de inversiones")


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}


@app.get("/inversiones", response_model=list[Inversion])
def inversiones(usuario_id: int):
    with conectar() as conn:
        return listar_inversiones(conn, usuario_id)


@app.get("/movimientos", response_model=PaginaMovimientos)
def movimientos(
    usuario_id: int,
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
            conn, usuario_id, tipo, desde, hasta, pagina, por_pagina
        )
    return {"pagina": pagina, "por_pagina": por_pagina, "total": total, "items": items}