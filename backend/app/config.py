"""Application configuration via pydantic-settings."""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """All configuration loaded from environment variables."""

    # Application
    app_env: str = Field(default="development", env="APP_ENV")
    secret_key: str = Field(..., env="SECRET_KEY")
    allowed_hosts: list[str] = Field(default=["localhost", "127.0.0.1"])

    # Database
    database_url: str = Field(..., env="DATABASE_URL")
    database_test_url: str = Field(default="", env="DATABASE_TEST_URL")

    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")

    # Anthropic
    anthropic_api_key: str = Field(..., env="ANTHROPIC_API_KEY")
    claude_model: str = Field(default="claude-sonnet-4-5", env="CLAUDE_MODEL")
    claude_max_tokens: int = Field(default=4096, env="CLAUDE_MAX_TOKENS")

    # SMART on FHIR
    fhir_base_url: str = Field(..., env="FHIR_BASE_URL")
    smart_client_id: str = Field(..., env="SMART_CLIENT_ID")
    smart_client_secret: str = Field(default="", env="SMART_CLIENT_SECRET")
    smart_redirect_uri: str = Field(..., env="SMART_REDIRECT_URI")
    smart_scopes: str = Field(
        default="patient/*.read launch openid fhirUser",
        env="SMART_SCOPES"
    )

    # NCBI / PubMed
    ncbi_api_key: str = Field(default="", env="NCBI_API_KEY")
    ncbi_email: str = Field(default="", env="NCBI_EMAIL")

    # De-identification
    presidio_analyzer_url: str = Field(
        default="http://localhost:5002", env="PRESIDIO_ANALYZER_URL"
    )
    presidio_anonymizer_url: str = Field(
        default="http://localhost:5001", env="PRESIDIO_ANONYMIZER_URL"
    )
    deid_confidence_threshold: float = Field(
        default=0.90, env="DEID_CONFIDENCE_THRESHOLD"
    )

    # JWT
    jwt_secret_key: str = Field(..., env="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_expiry_minutes: int = Field(default=60, env="JWT_EXPIRY_MINUTES")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()
