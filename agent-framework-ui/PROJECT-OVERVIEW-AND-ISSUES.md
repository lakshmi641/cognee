# Agent Framework UI — Project Overview, Issues & Challenges

## What is this project?

- **Standalone RAG app:** Upload documents → process with **Cognee** (knowledge graph + vectors in **Neo4j**) → **chat** with an AI agent over your data.
- **Auth:** **Scalekit** (JWT). Frontend (Next.js) + Backend (FastAPI) with backend-driven login.
- **Agent:** **Agno** agent with a search tool over Cognee; chat via **AG-UI** protocol (SSE streaming). Optional **A2A** (agent-to-agent).
- **LLM & embeddings:** Configurable — local **Ollama** or cloud **LiteLLM** (e.g. Gemini). Embeddings: Ollama (nomic-embed-text) or **Gemini** when LiteLLM + Gemini is set.
- **Stack:** Next.js 14, FastAPI, Cognee, Neo4j, LanceDB (or pgvector), Redis (optional session cache), Postgres (optional for Cognee/Agno).

---

## Issues & challenges (in points)

### Connectivity / “Could not reach the API”
- Frontend shows *Could not reach the API* when the **backend is not running** or not reachable.
- Backend can **stop** after uvicorn reload (e.g. changes under `.venv` after `pip install`) — user must restart it.
- **Run cognify** or long-running requests can **time out** in the browser; frontend then shows the same generic message.
- **Fix:** Keep backend running; use `--reload-exclude ".venv/*"`; check backend terminal for real errors.

### Embeddings — “Text too long for embedding model”
- **Cognee** creates document chunks (~8K chars). **Ollama** `nomic-embed-text` has a **small context length** and rejects these during **Run cognify**.
- Error: `ValueError: Text too long for embedding model: the input length exceeds the context length`.
- **Fix applied:** When **LITELLM_URL** + **LITELLM_API_KEY** (Gemini) are set, Cognee is configured to use **Gemini embeddings** (same key) so cognify doesn’t use Ollama for embeddings. Requires `cognee[gemini]` (and optionally `postgres`) in `requirements.txt`.

### LLM / Chat
- **LiteLLM proxy** misconfiguration (e.g. pointing to an unreachable host like `ollama.agentic.svc.cluster.local`) causes connection errors; backend then can’t reach the LLM.
- Some **Ollama** models (e.g. older llama3.2) sometimes return **raw tool-call JSON** instead of a natural-language answer; frontend filters this and shows a friendly message.
- **401 Unauthorized** on chat when the Scalekit JWT is expired; frontend clears token and redirects to login.

### Authentication / Scalekit
- **Callback / redirect:** If the OAuth callback runs in a **different tab** or storage is cleared, “No matching state” can occur; user must use **one tab** and log in again.
- **Port mismatch:** Frontend and Scalekit dashboard must agree (e.g. `http://localhost:3002` for redirect and post-logout URLs) or login/callback fail.
- Redirect and token handling were moved into `useEffect` in the callback page so they run reliably after mount.

### Windows-specific
- **PermissionError (WinError 5)** from `multiprocessing` / `CreateNamedPipe` when HuggingFace tokenizers (used by Cognee) spawn workers. **Mitigation:** Set `TOKENIZERS_PARALLELISM=false` at backend startup (done in `main.py`) and in the shell before uvicorn.
- **Neo4j AuraDB SSL:** On **Python 3.12 (Windows)**, the Neo4j async driver can raise `ssl_handshake_timeout ... got 0`. **Workaround:** Use **Python 3.11** for the backend venv when connecting to Neo4j AuraDB from Windows.

### Dependencies / environment
- **Python 3.11** recommended on Windows (Neo4j SSL + Cognee). **Python 3.12** can be used if Neo4j SSL works.
- **Missing packages:** e.g. `transformers` (and related) needed for Cognee; if a fresh venv is used, install `cognee[gemini,postgres]` and any extras so embeddings and DB work.
- **Large text on upload:** Long pasted text or big files can hit embedding context limits; upload route chunks text (~8K chars) before calling Cognee, but **cognify** still uses Cognee’s own chunking — hence benefit of Gemini embeddings for larger context.

### Operational
- **Multiple services:** Backend (8000), frontend (3001/3002), Neo4j, optional LiteLLM (4000), Redis, Postgres — all must be running and correctly configured for full flow.
- **Config spread:** LLM/embedding and auth settings live in `.env` (backend), `frontend/.env.local`, and Scalekit dashboard; mismatches cause subtle failures.
- **Documentation:** Credentials and steps are in `README.md`, `TESTING-AGENT.md`, `CREDENTIALS-FULL-PROCESS.md`, and `.env.example`; keeping them in sync with code and env is a ongoing task.
