from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    serpapi_api_key: str
    openai_api_key: str | None = None
    llm_base_url: str | None = None
    llm_model: str = "gpt-4o-mini"
    aws_region: str | None = None
    allowed_origins: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
