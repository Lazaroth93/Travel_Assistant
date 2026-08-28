"""Configuración global de la aplicación."""

from typing import List, Optional, Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración de la aplicación"""

    # API Configuration
    API_TITLE: str = "Travel Assistant API"
    API_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001", "*"]

    # LLM Provider Configuration
    LLM_PROVIDER: Literal["openai", "grok"] = "grok"

    # OpenAI Configuration
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4"

    # Grok/xAI Configuration
    GROK_API_KEY: Optional[str] = None
    GROK_MODEL: str = "grok-beta"

    # LLM Settings (applies to both providers)
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 2000

    # LangSmith Configuration (para observabilidad)
    LANGSMITH_API_KEY: Optional[str] = None
    LANGSMITH_PROJECT: str = "travel-assistant"
    LANGSMITH_ENABLED: bool = False

    # Server Configuration
    SERVER_HOST: str = "0.0.0.0"
    SERVER_PORT: int = 8000

    # Database/Storage (para futuro)
    DATABASE_URL: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
    )

    @property
    def llm_api_key(self) -> Optional[str]:
        """Obtiene la API key del proveedor actual"""
        if self.LLM_PROVIDER == "openai":
            return self.OPENAI_API_KEY
        elif self.LLM_PROVIDER == "grok":
            return self.GROK_API_KEY
        return None

    @property
    def llm_model(self) -> str:
        """Obtiene el modelo del proveedor actual"""
        if self.LLM_PROVIDER == "openai":
            return self.OPENAI_MODEL
        elif self.LLM_PROVIDER == "grok":
            return self.GROK_MODEL
        return "gpt-4"


# Instancia global de settings
settings = Settings()