from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "asistente_inversiones"
    db_user: str = "postgres"
    db_password: str
    jwt_secret: str
    jwt_minutos: int = 30
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_modelo: str = "qwen2.5:7b"
    ollama_timeout: float = 60

settings = Settings()