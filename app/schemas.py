from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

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

class ConsultaIA(BaseModel):
    model_config = ConfigDict(extra="forbid")

    consulta: Literal[
        "total_comprado", "total_vendido", "total_rentas", "no_respondible"
    ]
    tipo_inversion: Literal["bono", "accion", "fci", "plazo_fijo"] | None = None
    desde: date | None = None
    hasta: date | None = None

    @model_validator(mode="after")
    def fechas_en_orden(self):
        if self.desde and self.hasta and self.desde > self.hasta:
            raise ValueError("'desde' no puede ser posterior a 'hasta'")
        return self

class PreguntaEntrada(BaseModel):
    pregunta: str = Field(min_length=3, max_length=300)


class RespuestaPregunta(BaseModel):
    respondida: bool
    respuesta: str
    total: Decimal | None = None