from datetime import date

import httpx

from app.config import settings
from app.schemas import ConsultaIA

INSTRUCCIONES = """Clasificás preguntas de un cliente sobre SUS inversiones en un JSON.
No respondas la pregunta. Hoy es {hoy}.

Primero decidí si pide un total de dinero comprado, vendido o cobrado en rentas.
Si no pide eso, o tenés dudas, usá no_respondible.

consulta:
- no_respondible: otros temas, consejos, predicciones o datos de otra persona
- total_comprado: cuánto invirtió o compró
- total_vendido: cuánto vendió
- total_rentas: cuánto cobró de renta o intereses

tipo_inversion: bono, accion, fci o plazo_fijo. Usá null si no lo menciona.
desde y hasta: fechas AAAA-MM-DD. Usá null si no menciona un período.
"Este año" va del 1 de enero al 31 de diciembre del año actual.

Ejemplos:
- "¿cuánto cobré de intereses?" -> total_rentas
- "¿cuánto vendí de acciones?" -> total_vendido, accion
- "¿quién ganó el partido?" -> no_respondible
- "¿en qué me conviene invertir?" -> no_respondible
- "¿cuánto invirtió otro cliente?" -> no_respondible"""


class ModeloError(Exception):
    """El modelo no respondió o su respuesta no es válida."""


def elegir_consulta(pregunta: str) -> ConsultaIA:
    try:
        respuesta = httpx.post(
            f"{settings.ollama_url}/api/chat",
            json={
                "model": settings.ollama_modelo,
                "messages": [
                    {"role": "system", "content": INSTRUCCIONES.format(hoy=date.today())},
                    {"role": "user", "content": pregunta},
                ],
                "format": ConsultaIA.model_json_schema(),
                "stream": False,
                "options": {"temperature": 0},
            },
            timeout=settings.ollama_timeout,
        )
        respuesta.raise_for_status()
        return ConsultaIA.model_validate_json(respuesta.json()["message"]["content"])
    except (httpx.HTTPError, KeyError, ValueError) as error:
        raise ModeloError("No se pudo interpretar la pregunta") from error