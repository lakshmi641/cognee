"""Application settings from environment."""
from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Neo4j (Cognee graph store — required; Kuzu is not used)
    graph_database_provider: str = "neo4j"
    graph_database_url: str = ""  # e.g. neo4j+s://xxx.databases.neo4j.io or neo4j://localhost:7687
    graph_database_username: str = ""
    graph_database_password: str = ""

    # Scalekit
    scalekit_jwks_url: str = ""
    scalekit_audience: str = ""
    scalekit_issuer: str = ""
    scalekit_client_id: str = ""  # for backend OAuth flow (login/callback)
    scalekit_organization_id: str = ""  # optional; for backend /auth/login

    # LLM (for Cognee + Agno) — local Ollama or cloud LiteLLM
    llm_provider: str = "ollama"
    llm_model: str = "llama3.2"
    llm_endpoint: str = "http://localhost:11434/v1"
    llm_api_key: str = "ollama"
    # Cloud: LiteLLM proxy (overrides llm_endpoint/llm_api_key for agent when set)
    litellm_url: str = ""
    litellm_api_key: str = ""
    # Model name for LiteLLM (optional; when set, used instead of llm_model when litellm_url is set). Call proxy /v1/models to see valid names.
    litellm_model: str = ""

    # Embeddings
    embedding_provider: str = "ollama"
    embedding_model: str = "nomic-embed-text"
    embedding_endpoint: str = "http://localhost:11434/api/embed"
    embedding_dimensions: int = 768

    # Optional: per-user dataset prefix (e.g. user_<sub>)
    dataset_prefix: str = "user"

    # Redis (agent session/memory cache) — use REDIS_URL or REDIS_HOST+REDIS_PORT+REDIS_PASSWORD
    redis_url: str = ""
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: str = ""

    # Optional: PostgreSQL for agent run/session persistence (agno_db)
    agno_db_url: str = ""
    # Cognee relational DB (when using Cognee with Postgres)
    database_url: str = ""
    # Optional: remote Cognee API (if not running Cognee in-process)
    cognee_api_url: str = ""

    def get_redis_url(self) -> str:
        """Return redis_url, or build from redis_host/redis_port/redis_password if redis_url is empty."""
        if self.redis_url:
            return self.redis_url
        if not self.redis_host:
            return ""
        auth = f":{quote_plus(self.redis_password)}@" if self.redis_password else ""
        return f"redis://{auth}{self.redis_host}:{self.redis_port}/0"


def get_settings() -> Settings:
    return Settings()
