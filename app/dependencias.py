from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.seguridad import leer_token

esquema = HTTPBearer(auto_error=False)


def _no_autenticado(detalle: str) -> HTTPException:
    return HTTPException(
        status_code=401,
        detail=detalle,
        headers={"WWW-Authenticate": "Bearer"},
    )


def usuario_actual(
    credenciales: Annotated[HTTPAuthorizationCredentials | None, Depends(esquema)],
) -> dict:
    if credenciales is None:
        raise _no_autenticado("Falta el token")
    try:
        datos = leer_token(credenciales.credentials)
        return {"id": int(datos["sub"]), "rol": datos["rol"]}
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise _no_autenticado("Token inválido o vencido")

def solo_admin(usuario: Annotated[dict, Depends(usuario_actual)]) -> dict:
    if usuario["rol"] != "admin":
        raise HTTPException(status_code=403, detail="No tenés permiso para esto")
    return usuario