"""Agno agent with search_knowledge tool (Cognee). Optional Redis session/memory, optional Postgres."""
import logging

from agno.agent import Agent
from agno.models.openai import OpenAILike
from app.config import get_settings

logger = logging.getLogger(__name__)


async def search_knowledge(query: str, dataset: str) -> str:
    """Search the user's knowledge graph via Cognee."""
    import cognee
    from cognee.api.v1.search import SearchType
    results = await cognee.search(
        query,
        datasets=dataset,
        query_type=SearchType.GRAPH_COMPLETION,
        verbose=False,
    )
    parts = []
    for r in results:
        ans = getattr(r, "search_result", None) or getattr(r, "text_result", None)
        if isinstance(ans, list) and ans:
            ans = ans[0] if len(ans) == 1 else "\n".join(str(x) for x in ans)
        if ans:
            parts.append(str(ans))
        ctx = getattr(r, "context_result", None)
        if ctx and ctx not in parts:
            parts.append(f"Context: {ctx}")
    return "\n\n".join(parts) if parts else "No results found."


def create_agent(dataset: str):
    """Build Agno agent with search tool scoped to the given dataset. Uses Redis for session/memory when redis_url is set."""
    s = get_settings()

    async def _search(query: str) -> str:
        """Search the user's uploaded documents and knowledge graph. Use this when the user asks about their documents."""
        return await search_knowledge(query, dataset)

    # Optional: Redis for session/memory cache. Skip if Redis not running.
    redis_url = s.get_redis_url()
    db = None
    if redis_url:
        try:
            import redis
            r = redis.from_url(redis_url)
            r.ping()
            from agno.db.redis import RedisDb
            db = RedisDb(
                db_url=redis_url,
                db_prefix=f"agno:agent:{dataset}:",
            )
        except Exception as e:
            logger.info("Redis not available, agent will run without session storage: %s", e)

    # LLM: prefer LiteLLM proxy (cloud) when set; otherwise Ollama (local).
    if s.litellm_url:
        llm_base = s.litellm_url.rstrip("/")
        if not llm_base.endswith("/v1"):
            llm_base = f"{llm_base}/v1"
        llm_api_key = s.litellm_api_key or ""
        # LiteLLM proxy often expects e.g. "ollama/llama3.2" or a route name; use litellm_model if set
        model_id = (s.litellm_model or s.llm_model).strip() or s.llm_model
        logger.info("Using LiteLLM model_id=%s endpoint=%s", model_id, llm_base)
    else:
        llm_base = (s.llm_endpoint or "http://localhost:11434/v1").rstrip("/")
        if not llm_base.endswith("/v1"):
            llm_base = f"{llm_base}/v1"
        llm_api_key = s.llm_api_key or "ollama"
        model_id = s.llm_model

    agent = Agent(
        name="Knowledge Agent",
        model=OpenAILike(
            id=model_id,
            base_url=llm_base,
            api_key=llm_api_key,
        ),
        tools=[_search],
        instructions=[
            "You are a helpful assistant that answers questions using the user's uploaded documents.",
            f"You have access to search over the user's knowledge (dataset: {dataset}).",
            "When the user asks about their documents: first call the search tool with their question, then in your very next reply write a short answer in plain language (1-3 sentences) based on the search results. Never respond with only JSON or code.",
            "Answer concisely and cite the source when relevant.",
        ],
        markdown=True,
        db=db,
        add_history_to_context=True,
        num_history_runs=5,
    )
    return agent
