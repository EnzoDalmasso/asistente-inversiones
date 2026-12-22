from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel


class Inversion(BaseModel):
    id: int
    tipo: Literal["bono", "accion", "fci", "plazo_fijo"]
    instrumento: str


class Movimiento(BaseModel):
    id: int
    inversion_id: int
    tipo: Literal["compra", "venta", "renta"]
    monto: Decimal
    fecha: date


class PaginaMovimientos(BaseModel):
    pagina: int
    por_pagina: int
    total: int
    items: list[Movimiento]

class LoginEntrada(BaseModel):
    email: str
    password: str


class TokenSalida(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ResumenAdmin(BaseModel):
    clientes: int
    inversiones: int
    movimientos: int