from decimal import Decimal

from app.schemas import ConsultaIA

ACCIONES = {
    "total_comprado": "compraste",
    "total_vendido": "vendiste",
    "total_rentas": "cobraste rentas por",
}
TIPOS = {
    "bono": "bonos",
    "accion": "acciones",
    "fci": "fondos comunes",
    "plazo_fijo": "plazos fijos",
}


def formatear_pesos(monto: Decimal) -> str:
    texto = f"{monto:,.2f}"
    return "$ " + texto.replace(",", "_").replace(".", ",").replace("_", ".")


def redactar(consulta: ConsultaIA, total: Decimal) -> str:
    texto = f"Según tus movimientos, {ACCIONES[consulta.consulta]} {formatear_pesos(total)}"
    if consulta.tipo_inversion:
        texto += f" en {TIPOS[consulta.tipo_inversion]}"
    if consulta.desde:
        texto += f" desde el {consulta.desde:%d/%m/%Y}"
    if consulta.hasta:
        texto += f" hasta el {consulta.hasta:%d/%m/%Y}"
    return texto + "."