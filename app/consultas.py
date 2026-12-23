from datetime import date
from decimal import Decimal

import psycopg

from app.schemas import ConsultaIA


def listar_inversiones(conn: psycopg.Connection, usuario_id: int) -> list[dict]:
    return conn.execute(
        "SELECT id, tipo, instrumento FROM inversiones "
        "WHERE usuario_id = %s ORDER BY id",
        (usuario_id,),
    ).fetchall()


def listar_movimientos(
    conn: psycopg.Connection,
    usuario_id: int,
    tipo: str | None,
    desde: date | None,
    hasta: date | None,
    pagina: int,
    por_pagina: int,
) -> tuple[list[dict], int]:
    filtros = {"usuario_id": usuario_id, "tipo": tipo, "desde": desde, "hasta": hasta}
    base = (
        "FROM movimientos m "
        "JOIN inversiones i ON i.id = m.inversion_id "
        "WHERE i.usuario_id = %(usuario_id)s "
        "AND (%(tipo)s::text IS NULL OR m.tipo = %(tipo)s) "
        "AND (%(desde)s::date IS NULL OR m.fecha >= %(desde)s) "
        "AND (%(hasta)s::date IS NULL OR m.fecha <= %(hasta)s) "
    )
    total = conn.execute("SELECT COUNT(*) AS total " + base, filtros).fetchone()["total"]
    items = conn.execute(
        "SELECT m.id, m.inversion_id, m.tipo, m.monto, m.fecha "
        + base
        + "ORDER BY m.fecha DESC, m.id DESC LIMIT %(limite)s OFFSET %(offset)s",
        {**filtros, "limite": por_pagina, "offset": (pagina - 1) * por_pagina},
    ).fetchall()
    return items, total


def buscar_usuario_por_email(conn: psycopg.Connection, email: str) -> dict | None:
    return conn.execute(
        "SELECT id, password_hash, rol FROM usuarios WHERE email = %s",
        (email,),
    ).fetchone()


def resumen_admin(conn: psycopg.Connection) -> dict:
    return conn.execute(
        "SELECT "
        "(SELECT COUNT(*) FROM usuarios WHERE rol = 'cliente') AS clientes, "
        "(SELECT COUNT(*) FROM inversiones) AS inversiones, "
        "(SELECT COUNT(*) FROM movimientos) AS movimientos"
    ).fetchone()

MOVIMIENTO_POR_CONSULTA = {
    "total_comprado": "compra",
    "total_vendido": "venta",
    "total_rentas": "renta",
}


def calcular_total(
    conn: psycopg.Connection, usuario_id: int, consulta: ConsultaIA
) -> Decimal:
    return conn.execute(
        "SELECT COALESCE(SUM(m.monto), 0) AS total "
        "FROM movimientos m "
        "JOIN inversiones i ON i.id = m.inversion_id "
        "WHERE i.usuario_id = %(usuario_id)s "
        "AND m.tipo = %(movimiento)s "
        "AND (%(tipo_inversion)s::text IS NULL OR i.tipo = %(tipo_inversion)s) "
        "AND (%(desde)s::date IS NULL OR m.fecha >= %(desde)s) "
        "AND (%(hasta)s::date IS NULL OR m.fecha <= %(hasta)s)",
        {
            "usuario_id": usuario_id,
            "movimiento": MOVIMIENTO_POR_CONSULTA[consulta.consulta],
            "tipo_inversion": consulta.tipo_inversion,
            "desde": consulta.desde,
            "hasta": consulta.hasta,
        },
    ).fetchone()["total"]