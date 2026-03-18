"""FastAPI app: Cognee (Neo4j) + Scalekit auth + AG-UI + A2A + upload/cognify/search/chat."""
import os

# Avoid multiprocessing named pipes on Windows (WinError 5) from HuggingFace tokenizers / Cognee
if "TOKENIZERS_PARALLELISM" not in os.environ:
    os.environ["TOKENIZERS_PARALLELISM"] = "false"

# Force LiteLLM+Gemini for LLM (chat/structured output) when configured, before Cognee or any config is loaded.
# Embeddings will use Cognee's default (OpenAI-compatible / local) configuration instead of going through LiteLLM.
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass
if os.environ.get("LITELLM_URL") and os.environ.get("LITELLM_API_KEY"):
    # LLM (structured output / chat) via LiteLLM proxy, using OpenAI-compatible client
    base = os.environ["LITELLM_URL"].rstrip("/")
    llm_endpoint = base if base.endswith("/v1") else f"{base}/v1"
    os.environ["LLM_PROVIDER"] = "openai"
    os.environ["LLM_ENDPOINT"] = llm_endpoint
    os.environ["LLM_API_KEY"] = os.environ["LITELLM_API_KEY"]
    if os.environ.get("LITELLM_MODEL"):
        os.environ["LLM_MODEL"] = os.environ["LITELLM_MODEL"]

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.cognee_config import configure_cognee
from app.routes import upload_router, cognify_router, search_router, chat_router, datasets_router, auth_router, agui_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_cognee()
    # A2A: expose one default knowledge agent for agent-to-agent calls
    try:
        from app.agent import create_agent
        from agno.os.interfaces.a2a import A2A
        default_dataset = os.environ.get("DEFAULT_DATASET", "default")
        a2a_agent = create_agent(dataset=default_dataset)
        a2a_agent.id = "knowledge"
        a2a_interface = A2A(agents=[a2a_agent], prefix="/a2a")
        app.include_router(a2a_interface.get_router())
    except Exception:
        pass
    yield


app = FastAPI(
    title="Agent Framework API",
    description="Document upload, Cognee (Neo4j) knowledge graph, and RAG chat with Scalekit auth",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(upload_router)
app.include_router(cognify_router)
app.include_router(search_router)
app.include_router(chat_router)
app.include_router(datasets_router)
if agui_router is not None:
    app.include_router(agui_router)


@app.get("/health")
def health():
    return {"status": "ok"}
