from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


def _truthy(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass(frozen=True)
class Settings:
    app_name: str = "amzn-stock-agent"
    aws_region: str = os.getenv("AWS_REGION", "us-east-1")
    llm_provider: str = os.getenv("LLM_PROVIDER", "bedrock").lower()
    bedrock_model_id: str = os.getenv("BEDROCK_MODEL_ID", "us.amazon.nova-lite-v1:0")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    docs_dir: Path = Path(os.getenv("DOCS_DIR", "base de conocimiento"))
    retrieval_top_k: int = int(os.getenv("RETRIEVAL_TOP_K", "5"))
    cognito_auth_disabled: bool = _truthy(os.getenv("COGNITO_AUTH_DISABLED"), default=False)
    cognito_user_pool_id: str | None = os.getenv("COGNITO_USER_POOL_ID")
    cognito_app_client_id: str | None = os.getenv("COGNITO_APP_CLIENT_ID")
    cognito_issuer: str | None = os.getenv("COGNITO_ISSUER")
    langfuse_public_key: str | None = os.getenv("LANGFUSE_PUBLIC_KEY")
    langfuse_secret_key: str | None = os.getenv("LANGFUSE_SECRET_KEY")
    langfuse_base_url: str = os.getenv("LANGFUSE_BASE_URL", os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com"))
    langfuse_tracing_environment: str = os.getenv("LANGFUSE_TRACING_ENVIRONMENT", "default")

    @property
    def issuer(self) -> str | None:
        if self.cognito_issuer:
            return self.cognito_issuer.rstrip("/")
        if self.cognito_user_pool_id:
            return f"https://cognito-idp.{self.aws_region}.amazonaws.com/{self.cognito_user_pool_id}"
        return None

    @property
    def docs_path(self) -> Path:
        return self.docs_dir if self.docs_dir.is_absolute() else Path.cwd() / self.docs_dir


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
