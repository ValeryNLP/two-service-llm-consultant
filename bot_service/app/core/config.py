from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "bot-service"
    ENV: str = "local"
    TELEGRAM_BOT_TOKEN: str = ""
    JWT_SECRET: str = "change_me_super_secret"
    JWT_ALG: str = "HS256"
    REDIS_URL: str = "redis://localhost:6379/0"
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672//"
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENROUTER_MODEL: str = "nvidia/nemotron-3-super-120b-a12b:free"
    OPENROUTER_SITE_URL: str = "https://example.com"
    OPENROUTER_APP_NAME: str = "bot-service"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
