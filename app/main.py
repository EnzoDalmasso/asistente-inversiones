from fastapi import FastAPI

app = FastAPI(title="Asistente de inversiones")


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}