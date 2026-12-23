# Asistente de inversiones

**Español** | [English](README.en.md)

API REST donde un cliente inicia sesión, consulta sus inversiones y hace preguntas en lenguaje natural, como *"¿cuánto invertí en bonos este año?"*.

El foco del proyecto es **usar un modelo de IA sin confiar en él**: el modelo interpreta la pregunta, pero no escribe SQL, no accede a la base y no produce ninguna cifra.

> Proyecto de práctica con datos ficticios.

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)

## En pocas palabras

| Qué demuestra | Cómo |
|---|---|
| **Integración de IA** | Un modelo local (Ollama) traduce la pregunta a una consulta permitida |
| **Seguridad** | Login con JWT, contraseñas hasheadas, roles y aislamiento de datos por cliente |
| **Control de la IA** | Salida validada, cifras siempre de la base y pruebas de *prompt injection* |
| **SQL** | Consultas escritas a mano y parametrizadas, y un índice que bajó una consulta de 31,8 ms a 0,6 ms |
| **Calidad** | 20 pruebas automáticas que no necesitan el modelo real |

## Ejemplo

```http
POST /preguntar
Authorization: Bearer <token>
Content-Type: application/json

{"pregunta": "¿Cuánto invertí en bonos este año?"}
```

```json
{
  "respondida": true,
  "respuesta": "Según tus movimientos, compraste $ 50.000,00 en bonos desde el 01/01/2026 hasta el 31/12/2026.",
  "total": "50000.00"
}
```

Si la pregunta queda fuera de lo que puede responder, la API lo dice en lugar de improvisar:

```json
{
  "respondida": false,
  "respuesta": "No puedo responder eso. Preguntame por tus compras, ventas o rentas.",
  "total": null
}
```

## Cómo funciona una pregunta

```mermaid
sequenceDiagram
    actor C as Cliente
    participant A as API
    participant M as Modelo (Ollama)
    participant B as PostgreSQL

    C->>A: Pregunta + token
    A->>A: Valida el token y obtiene el id del cliente
    A->>M: Instrucciones + pregunta (sin datos del cliente)
    M-->>A: JSON con consulta y filtros
    A->>A: Valida el JSON con Pydantic
    A->>B: SQL propio, parametrizado, con el id del token
    B-->>A: Total
    A-->>C: Texto armado por código con el total
```

## Decisiones de diseño

**El modelo elige, no escribe SQL.** Devuelve un JSON con una consulta de una lista cerrada (`total_comprado`, `total_vendido`, `total_rentas` o `no_respondible`) y filtros opcionales. Cualquier valor o campo de más se rechaza.

**El id del cliente sale siempre del token.** Nunca de la URL, de la pregunta ni del modelo. Si el modelo interpreta mal "¿cuánto invirtió otra persona?", el cliente recibe, como mucho, sus propios datos.

**Las cifras salen de la base.** El texto se arma con una plantilla, así que el modelo no puede inventar números. La respuesta indica qué se sumó y de qué período, para que una mala interpretación quede a la vista.

**Validar el formato no alcanza.** En las pruebas, el modelo respondió a una pregunta sobre el clima con un JSON válido que pedía el total de rentas. Se corrigió con ejemplos en las instrucciones y con `no_respondible` como salida ante la duda.

**El modelo se puede cambiar.** Toda la comunicación con Ollama está en `app/modelo.py`, con timeout y un único tipo de error. Pasar a una API externa implica modificar ese módulo y su configuración.

## Seguridad

| Riesgo | Medida |
|---|---|
| Inyección SQL | Los valores viajan como parámetros, nunca dentro del texto SQL |
| Ver datos de otro cliente | Todas las consultas de cliente filtran por el id del token |
| Token falso o vencido | Se verifican firma, algoritmo y vencimiento (30 minutos por defecto) |
| Robo de contraseñas | Hash Argon2 con sal; la original no se guarda |
| Acceso a funciones de administración | Control de rol: responde 403 a un cliente |
| *Prompt injection* | La salida del modelo se trata como no confiable y se valida |
| Exposición de datos al modelo | La API no le agrega nombre, email ni id del cliente |
| Claves en el repositorio | Configuración en `.env`, excluido de Git |

## Rendimiento

Medición con `EXPLAIN ANALYZE` de los últimos 20 movimientos de un cliente, sobre unos 200.000 registros:

| | Sin índice | Con índice |
|---|---|---|
| Acceso a `movimientos` | Lee la tabla completa | Usa el índice |
| Bloques consultados | 3.374 | 619 |
| Tiempo de ejecución | 31,8 ms | 0,6 ms |

PostgreSQL no indexa automáticamente las claves foráneas. El índice `(inversion_id, fecha)` permite ir directo a los movimientos de cada inversión. El costo es más espacio y escrituras algo más lentas.

Son valores de una sola corrida local, con los datos ya en memoria. Para repetirla, sobre una base recién creada con `schema.sql` y `app.seed`:

```powershell
psql -U postgres -d asistente_inversiones -c "DROP INDEX idx_movimientos_inversion_fecha;"
psql -U postgres -d asistente_inversiones -P pager=off -f sql/carga_masiva.sql -f sql/medir.sql -c "CREATE INDEX idx_movimientos_inversion_fecha ON movimientos (inversion_id, fecha);" -f sql/medir.sql
python -m app.seed
```

## Endpoints

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| `GET` | `/salud` | Público | Comprueba que la API responde |
| `POST` | `/login` | Público | Devuelve un token JWT |
| `GET` | `/inversiones` | Autenticado | Inversiones propias |
| `GET` | `/movimientos` | Autenticado | Movimientos propios, con paginación y filtros por tipo y fecha |
| `POST` | `/preguntar` | Autenticado | Pregunta en lenguaje natural |
| `GET` | `/admin/resumen` | Admin | Totales generales |

**Errores:** `400` rango de fechas invertido · `401` sin autenticar · `403` sin permiso · `422` datos inválidos · `503` modelo no disponible o con una respuesta inválida.

## Estructura

```text
app/
├── main.py          Endpoints
├── dependencias.py  Autenticación y control de rol
├── seguridad.py     Hash de contraseñas y JWT
├── consultas.py     Todo el SQL de la API
├── modelo.py        Comunicación con el modelo de IA
├── redaccion.py     Texto de las respuestas
├── schemas.py       Modelos de entrada y salida
├── config.py        Configuración desde .env
├── db.py            Conexión a PostgreSQL
└── seed.py          Datos de prueba
sql/                 Esquema, carga masiva y medición
tests/               Pruebas automáticas
```

## Instalación

Necesitás Python 3.12 o superior, PostgreSQL y [Ollama](https://ollama.com). Los comandos son para PowerShell.

**1. Código y dependencias**

```powershell
git clone https://github.com/EnzoDalmasso/asistente-inversiones.git
cd asistente-inversiones
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**2. Configuración**

```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

En `.env`, completá `DB_PASSWORD` con la clave de PostgreSQL y `JWT_SECRET` con el valor generado.

**3. Base de datos y modelo**

```powershell
psql -U postgres -c "CREATE DATABASE asistente_inversiones;"
psql -U postgres -d asistente_inversiones -f sql/schema.sql
python -m app.seed
ollama pull qwen2.5:7b
```

> `schema.sql` y `app.seed` borran los datos existentes. Usalos solo en una base de desarrollo.

**4. Ejecución**

```powershell
fastapi dev app/main.py
```

La documentación interactiva queda en `http://127.0.0.1:8000/docs`. Usuarios de prueba, todos con la contraseña `demo1234`: `ana@ejemplo.com`, `bruno@ejemplo.com` y `admin@ejemplo.com`.

## Pruebas

```powershell
python -m pytest -v
```

Usan PostgreSQL y reemplazan el modelo por uno falso, para poder simular sus peores respuestas. **Recargan los datos de prueba**, así que no deben correrse sobre una base con información real.

Cubren el aislamiento entre clientes, tokens falsificados y vencidos, roles, salidas maliciosas del modelo, modelo caído o lento, y que no se le envíen el nombre ni el email del cliente.

## Limitaciones y próximos pasos

- El asistente responde totales de compras, ventas y rentas; no compara períodos ni da consejos.
- Un modelo de 7B puede interpretar mal una pregunta. El diseño limita el daño, no elimina el error.
- Para producción faltarían límite de intentos en el login, HTTPS, un pool de conexiones y un usuario de base con permisos mínimos.
- `/movimientos` pagina con `OFFSET`; con mucho volumen convendría paginar por cursor.

## Autor

**Enzo Dalmasso**, desarrollador backend

[GitHub](https://github.com/EnzoDalmasso) · [LinkedIn](https://linkedin.com/in/enzo-dalmasso-804a78237) · [Portfolio](https://porfolio-enzo-dalmasso.vercel.app)
