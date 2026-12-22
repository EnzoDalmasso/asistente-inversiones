from datetime import date
from decimal import Decimal

from app.db import conectar
from app.seguridad import hashear_password

# Solo para practicar: usuarios ficticios con una contraseña de demostración.
PASSWORD_DEMO = "demo1234"


# (nombre, email, rol)
USUARIOS = [
    ("Ana Pérez", "ana@ejemplo.com", "cliente"),
    ("Bruno Gómez", "bruno@ejemplo.com", "cliente"),
    ("Admin Demo", "admin@ejemplo.com", "admin"),
]

# (email del dueño, tipo, instrumento)
INVERSIONES = [
    ("ana@ejemplo.com", "bono", "AL30"),
    ("ana@ejemplo.com", "accion", "YPF"),
    ("ana@ejemplo.com", "fci", "Fondo Renta Pesos"),
    ("bruno@ejemplo.com", "bono", "GD30"),
    ("bruno@ejemplo.com", "plazo_fijo", "Plazo fijo 30 dias"),
]

# (instrumento, tipo, monto, fecha)
MOVIMIENTOS = [
    ("AL30", "compra", Decimal("100000.00"), date(2025, 3, 10)),
    ("AL30", "renta", Decimal("2500.00"), date(2025, 7, 9)),
    ("AL30", "compra", Decimal("50000.00"), date(2026, 2, 15)),
    ("AL30", "renta", Decimal("3100.00"), date(2026, 7, 9)),
    ("YPF", "compra", Decimal("80000.00"), date(2026, 1, 20)),
    ("YPF", "venta", Decimal("30000.00"), date(2026, 5, 12)),
    ("Fondo Renta Pesos", "compra", Decimal("200000.00"), date(2026, 3, 3)),
    ("GD30", "compra", Decimal("150000.00"), date(2026, 2, 1)),
    ("GD30", "renta", Decimal("4200.00"), date(2026, 7, 9)),
    ("Plazo fijo 30 dias", "compra", Decimal("300000.00"), date(2026, 4, 10)),
    ("Plazo fijo 30 dias", "renta", Decimal("9800.00"), date(2026, 5, 10)),
]


def cargar() -> None:
    with conectar() as conn:
        conn.execute("TRUNCATE movimientos, inversiones, usuarios RESTART IDENTITY")

        id_usuario = {}
        for nombre, email, rol in USUARIOS:
            fila = conn.execute(
                "INSERT INTO usuarios (nombre, email, password_hash, rol) "
                "VALUES (%s, %s, %s, %s) RETURNING id",
                (nombre, email, hashear_password(PASSWORD_DEMO), rol),
            ).fetchone()
            id_usuario[email] = fila["id"]

        id_inversion = {}
        for email, tipo, instrumento in INVERSIONES:
            fila = conn.execute(
                "INSERT INTO inversiones (usuario_id, tipo, instrumento) "
                "VALUES (%s, %s, %s) RETURNING id",
                (id_usuario[email], tipo, instrumento),
            ).fetchone()
            id_inversion[instrumento] = fila["id"]

        for instrumento, tipo, monto, fecha in MOVIMIENTOS:
            conn.execute(
                "INSERT INTO movimientos (inversion_id, tipo, monto, fecha) "
                "VALUES (%s, %s, %s, %s)",
                (id_inversion[instrumento], tipo, monto, fecha),
            )


if __name__ == "__main__":
    cargar()
    print("Datos de prueba cargados")