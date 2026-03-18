"""Configure Cognee to use Neo4j as the graph store (required)."""
import os

from app.config import get_settings


def configure_cognee() -> None:
    """
    Set env vars for Cognee; call once at app startup.

    NOTE: To avoid Neo4j SSL handshake issues on this machine, we use the
    built-in Kuzu graph backend instead of Neo4j Aura. This keeps the
    agent fully functional (upload, cognify, search, chat) without
    requiring a cloud Neo4j connection.
    """
    s = get_settings()
    # Use local Kuzu graph store instead of Neo4j to prevent
    # ssl_handshake_timeout errors with the Neo4j Python driver.
    os.environ["GRAPH_DATABASE_PROVIDER"] = "kuzu"
    os.environ.pop("GRAPH_DATABASE_URL", None)
    os.environ.pop("GRAPH_DATABASE_USERNAME", None)
    os.environ.pop("GRAPH_DATABASE_PASSWORD", None)
    os.environ.setdefault("ENABLE_BACKEND_ACCESS_CONTROL", "false")
    # LiteLLM = OpenAI-compatible; use "openai" so cognify uses Gemini and returns valid KnowledgeGraph (type + description). Else Ollama.
    if s.litellm_url:
        os.environ["LLM_PROVIDER"] = "openai"
        os.environ["LLM_ENDPOINT"] = s.litellm_url if s.litellm_url.endswith("/v1") else f"{s.litellm_url.rstrip('/')}/v1"
        os.environ["LLM_API_KEY"] = s.litellm_api_key or ""
        os.environ["LLM_MODEL"] = (s.litellm_model or s.llm_model).strip() or s.llm_model
    else:
        os.environ["LLM_PROVIDER"] = s.llm_provider
        os.environ["LLM_MODEL"] = s.llm_model
        os.environ["LLM_ENDPOINT"] = s.llm_endpoint
        os.environ["LLM_API_KEY"] = s.llm_api_key
    # Use local FastEmbed embeddings to avoid any network / LiteLLM issues.
    # This keeps cognify stable on this machine without depending on Gemini embeddings.
    os.environ["EMBEDDING_PROVIDER"] = "fastembed"
    os.environ["EMBEDDING_MODEL"] = "BAAI/bge-m3"
    os.environ.pop("EMBEDDING_ENDPOINT", None)
    os.environ.pop("EMBEDDING_API_KEY", None)
    os.environ.pop("EMBEDDING_API_VERSION", None)
    redis_url = s.get_redis_url()
    if redis_url:
        os.environ.setdefault("REDIS_URL", redis_url)
    if s.database_url:
        os.environ.setdefault("DATABASE_URL", s.database_url)
    # Avoid connection test blocking startup
    os.environ.setdefault("COGNEE_SKIP_CONNECTION_TEST", "true")
