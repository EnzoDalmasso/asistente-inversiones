# Investment Assistant

[Español](README.md) | **English**

REST API where a client logs in, checks their investments and asks questions in natural language, such as *"how much did I invest in bonds this year?"*.

The project focuses on **using an AI model without trusting it**: the model interprets the question, but it does not write SQL, has no access to the database and never produces a figure.

> Practice project with fictional data. Code, API messages and AI instructions are in Spanish.

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)

## At a glance

| What it shows | How |
|---|---|
| **AI integration** | A local model (Ollama) translates the question into an allowed query |
| **Security** | JWT login, hashed passwords, roles and per-client data isolation |
| **AI control** | Validated output, figures always taken from the database and prompt injection tests |
| **SQL** | Handwritten, parameterized queries, and an index that cut one query from 31.8 ms to 0.6 ms |
| **Quality** | 20 automated tests that do not need the real model |

## Example

*"How much did I invest in bonds this year?"*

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

If the question is outside its scope, the API says so instead of improvising:

```json
{
  "respondida": false,
  "respuesta": "No puedo responder eso. Preguntame por tus compras, ventas o rentas.",
  "total": null
}
```

## How a question is processed

```mermaid
sequenceDiagram
    actor C as Client
    participant A as API
    participant M as Model (Ollama)
    participant B as PostgreSQL

    C->>A: Question + token
    A->>A: Validates the token and gets the client id
    A->>M: Instructions + question (no client data)
    M-->>A: JSON with query and filters
    A->>A: Validates the JSON with Pydantic
    A->>B: Own parameterized SQL, with the id from the token
    B-->>A: Total
    A-->>C: Text built by code with the total
```

## Design decisions

**The model chooses, it does not write SQL.** It returns a JSON with one query from a closed list (`total_comprado` for purchases, `total_vendido` for sales, `total_rentas` for income, or `no_respondible` when it cannot be answered) and optional filters. Any extra value or field is rejected.

**The client id always comes from the token.** Never from the URL, the question or the model. If the model misreads "how much did someone else invest?", the client gets, at most, their own data.

**Figures come from the database.** The text is built from a template, so the model cannot make up numbers. The answer states what was added up and for which period, so a misinterpretation is visible.

**Validating the format is not enough.** During testing, the model answered a question about the weather with a valid JSON asking for total income. This was fixed by adding examples to the instructions and making `no_respondible` the choice when in doubt.

**The model can be replaced.** All communication with Ollama lives in `app/modelo.py`, with a timeout and a single error type. Moving to an external API means changing that module and its settings.

## Security

| Risk | Measure |
|---|---|
| SQL injection | Values travel as parameters, never inside the SQL text |
| Access to another client's data | Every client query filters by the id in the token |
| Forged or expired token | Signature, algorithm and expiration are verified (30 minutes by default) |
| Password theft | Salted Argon2 hash; the original is never stored |
| Access to admin features | Role check: clients get a 403 |
| Prompt injection | Model output is treated as untrusted and validated |
| Data exposure to the model | The API does not add the client's name, email or id |
| Secrets in the repository | Settings live in `.env`, excluded from Git |

## Endpoints

| Method | Path | Access | Description |
|---|---|---|---|
| `GET` | `/salud` | Public | Health check |
| `POST` | `/login` | Public | Returns a JWT |
| `GET` | `/inversiones` | Authenticated | The client's own investments |
| `GET` | `/movimientos` | Authenticated | The client's own transactions, paginated and filterable by type and date |
| `POST` | `/preguntar` | Authenticated | Natural language question |
| `GET` | `/admin/resumen` | Admin | Overall totals |

**Errors:** `400` inverted date range · `401` not authenticated · `403` not allowed · `422` invalid data · `503` model unavailable or invalid model response.

## Performance

Measured with `EXPLAIN ANALYZE`, fetching a client's latest 20 transactions out of about 200,000 rows:

| | Without index | With index |
|---|---|---|
| Access to `movimientos` | Reads the whole table | Uses the index |
| Blocks accessed | 3,374 | 619 |
| Execution time | 31.8 ms | 0.6 ms |

PostgreSQL does not index foreign keys automatically. The `(inversion_id, fecha)` index goes straight to each investment's transactions. The cost is extra storage and slightly slower writes.

These values come from a single local run with the data already in memory. To repeat it, on a database freshly created with `schema.sql` and `app.seed`:

```powershell
psql -U postgres -d asistente_inversiones -c "DROP INDEX idx_movimientos_inversion_fecha;"
psql -U postgres -d asistente_inversiones -P pager=off -f sql/carga_masiva.sql -f sql/medir.sql -c "CREATE INDEX idx_movimientos_inversion_fecha ON movimientos (inversion_id, fecha);" -f sql/medir.sql
python -m app.seed
```

## Structure

```text
app/
├── main.py          Endpoints
├── dependencias.py  Authentication and role checks
├── seguridad.py     Password hashing and JWT
├── consultas.py     All the API's SQL
├── modelo.py        Communication with the AI model
├── redaccion.py     Answer text
├── schemas.py       Input and output models
├── config.py        Settings from .env
├── db.py            PostgreSQL connection
└── seed.py          Test data
sql/                 Schema, bulk load and measurement
tests/               Automated tests
```

## Setup

You need Python 3.12 or later, PostgreSQL and [Ollama](https://ollama.com). Commands are for PowerShell.

**1. Code and dependencies**

```powershell
git clone https://github.com/EnzoDalmasso/asistente-inversiones.git
cd asistente-inversiones
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**2. Configuration**

```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

In `.env`, set `DB_PASSWORD` to your PostgreSQL password and `JWT_SECRET` to the generated value.

**3. Database and model**

```powershell
psql -U postgres -c "CREATE DATABASE asistente_inversiones;"
psql -U postgres -d asistente_inversiones -f sql/schema.sql
python -m app.seed
ollama pull qwen2.5:7b
```

> `schema.sql` and `app.seed` delete existing data. Use them only on a development database.

**4. Run**

```powershell
fastapi dev app/main.py
```

Interactive documentation is available at `http://127.0.0.1:8000/docs`. Test users, all with the password `demo1234`: `ana@ejemplo.com`, `bruno@ejemplo.com` and `admin@ejemplo.com`.

## Tests

```powershell
python -m pytest -v
```

They use PostgreSQL and replace the model with a fake one, to simulate its worst responses. **They reload the test data**, so they must not be run against a database with real information.

They cover isolation between clients, forged and expired tokens, roles, malicious model output, an unavailable or slow model, and that the client's name and email are not sent to it.

## Limitations and next steps

- The assistant answers totals for purchases, sales and income; it does not compare periods or give advice.
- A 7B model can misinterpret a question. The design limits the damage, it does not remove the error.
- Production use would require login rate limiting, HTTPS, a connection pool and a database user with minimal permissions.
- `/movimientos` paginates with `OFFSET`; cursor pagination would suit larger volumes better.

## Author

**Enzo Dalmasso**, backend developer

[GitHub](https://github.com/EnzoDalmasso) · [LinkedIn](https://linkedin.com/in/enzo-dalmasso-804a78237) · [Portfolio](https://porfolio-enzo-dalmasso.vercel.app)
