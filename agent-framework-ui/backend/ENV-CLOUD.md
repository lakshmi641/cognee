# Cloud credentials (LiteLLM, Redis, Postgres)

When your models are deployed on a cloud GPU instance and you use LiteLLM proxy, Redis, and Postgres, set these in `backend/.env`:

| Variable | Description |
|----------|-------------|
| `LITELLM_URL` | LiteLLM proxy base URL (e.g. `https://litellm-proxy-xxxx.run.app`) |
| `LITELLM_API_KEY` | API key for the LiteLLM proxy |
| `LITELLM_MODEL` | Model id the proxy expects (e.g. `ollama/llama3.2`). If you get "Invalid model name", call `GET /v1/models` on your proxy and set this to one of the listed model ids. |
| `REDIS_HOST` | Redis host (e.g. `localhost` if using Cloud SQL Proxy or tunnel) |
| `REDIS_PORT` | Redis port (e.g. `6379`) |
| `REDIS_PASSWORD` | Redis password (special characters are OK; URL-encoding is applied) |
| `AGNO_DB_URL` | PostgreSQL URL for Agno agent session persistence |
| `DATABASE_URL` | PostgreSQL URL for Cognee / agent DB (if used) |
| `COGNEE_API_URL` | Optional: remote Cognee API base URL (if not running Cognee in-process) |

- If you set **`LITELLM_URL`**, the backend uses it for the chat agent (and Cognee LLM) instead of local Ollama.
- **Redis**: you can set either `REDIS_URL=redis://:password@host:port/0` or `REDIS_HOST` + `REDIS_PORT` + `REDIS_PASSWORD`.
- Keep **Neo4j**, **Scalekit**, and **embedding** vars as needed (embeddings can stay local or point to your LiteLLM/embedding endpoint if supported).

After editing `.env`, restart the backend: `uvicorn app.main:app --reload --port 8000`.

---

## Troubleshooting: "Cannot connect to host ollama.agentic.svc.cluster.local:11434"

This means the **LiteLLM proxy** is configured to route `ollama/llama3.2` to an Ollama service at `ollama.agentic.svc.cluster.local:11434` (a Kubernetes internal hostname). The proxy cannot resolve or reach that host (e.g. if the proxy runs on Cloud Run and Ollama is inside a different cluster).

**Option A – Fix the LiteLLM proxy config**

- In the environment where the proxy runs, ensure it can reach Ollama. For example:
  - Run the proxy inside the same Kubernetes cluster as Ollama so `ollama.agentic.svc.cluster.local` resolves, or
  - Change the proxy’s config so the `ollama/llama3.2` model group uses a **reachable** Ollama base URL (e.g. your cloud GPU instance’s Ollama URL or a public endpoint), not `ollama.agentic.svc.cluster.local`.

**Option B – Bypass the proxy and use Ollama directly**

If you have a **direct URL** to Ollama that your backend can reach (e.g. `https://your-ollama-host.run.app` or `http://your-gpu-ip:11434`):

1. In `backend/.env`, **comment out or remove** the LiteLLM variables so the backend uses local Ollama config:
   - Comment out: `LITELLM_URL`, `LITELLM_API_KEY`, `LITELLM_MODEL`
2. Point the backend at your Ollama instance:
   - `LLM_ENDPOINT=https://your-ollama-host.run.app/v1` (or `http://your-gpu-ip:11434/v1`)
   - `LLM_MODEL=llama3.2`
   - `LLM_API_KEY=ollama` (or whatever the endpoint expects)
3. Restart the backend.

The agent will then call Ollama at `LLM_ENDPOINT` instead of going through the proxy.
