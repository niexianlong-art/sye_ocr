from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # App
    APP_NAME: str = "SYE_OCR"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "sye_ocr"
    DB_PASSWORD: str = "sye_ocr_secret"
    DB_NAME: str = "sye_ocr"

    @property
    def database_url(self) -> str:
        return (
            f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
        )

    @property
    def database_url_sync(self) -> str:
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
        )

    # Redis / Celery
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    @property
    def redis_url(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    @property
    def celery_broker_url(self) -> str:
        return self.redis_url

    @property
    def celery_result_backend(self) -> str:
        return self.redis_url

    # File storage
    UPLOAD_DIR: str = "./data/images"
    TEMPLATE_DIR: str = "./data/templates"

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Chunked upload (宪法 4.1)
    CHUNK_SIZE: int = 20

    # Dual-engine router (宪法 4.3)
    LOCAL_QUEUE_OVERFLOW: int = 200

    # Department keys (宪法 3.2)
    DEPT_HEADER_KEY: str = "X-Department-Key"

    # Cloud LLM (Mode B / SEMI_MOCK)
    CLOUD_LLM_ENDPOINT: str = "https://api.openai.com/v1"
    CLOUD_LLM_API_KEY: str = ""
    CLOUD_LLM_MODEL: str = "gpt-4o-mini"

    model_config = {"env_prefix": "SYE_", "env_file": ".env"}


settings = Settings()
