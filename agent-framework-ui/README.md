# Agent Framework UI

Standalone agent application: **document upload → Cognee (Neo4j) → RAG search** with **Scalekit** authentication. No PMS dependency.

## Architecture

```
+------------------+     HTTPS + JWT      +------------------------------------------+
|  Next.js Frontend| <=================> |  FastAPI Backend (Python 3.12)           |
|  :3000           |   Scalekit auth     |  :8000                                    |
|                  |                     |                                            |
|  - Doc upload    |                     |  - POST /api/upload   (file/text ingest)   |
|  - Chat (AG-UI)  |                     |  - POST /api/cognify  (process → Neo4j)    |
|  - Scalekit login|                     |  - POST /api/search   (hybrid search)      |
|  @ag-ui/client   |                     |  - POST /agui         (AG-UI protocol SSE)  |
|                  |                     |  - GET  /agui/status                       |
+------------------+                     |  - POST /api/chat      (legacy JSON)       |
                                        |  - GET  /api/datasets                      |
                                        |  - A2A  /a2a/agents/{id}/... (agent-to-agent) |
                                        |                                            |
                                        |  Cognee SDK → Neo4j (graph) + LanceDB/SQL  |
                                        |  Agno agent → LiteLLM/Ollama                |
                                        |  Auth → Scalekit JWKS verify                |
                                        +------------------------------------------+
```

## Stack

| Layer        | Technology |
|-------------|------------|
| Auth        | Scalekit (JWT via JWKS) |
| Graph store | **Neo4j** (required; Cognee uses Neo4j only, not Kuzu) |
| Vector store| Cognee default (LanceDB) or pgvector |
| LLM         | Ollama / LiteLLM (configurable) |
| Agent       | Agno |
| Agent UI    | **AG-UI** (POST /agui, SSE streaming) + **A2A** (Agent-to-Agent at /a2a) |
| Backend     | FastAPI |
| Frontend    | Next.js 14 + **@ag-ui/client** (HttpAgent) for chat |

## Prerequisites

- Python 3.12
- Node 18+
- Neo4j 5.x (local or Aura)
- Scalekit app (for JWKS URL and env). If you skip Scalekit, leave `SCALEKIT_JWKS_URL` empty; the backend will reject protected routes unless you add optional auth or a dev bypass.

## Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env: NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, SCALEKIT_JWKS_URL, etc.
uvicorn app.main:app --reload --port 8000
```

## Frontend Setup

```bash
cd frontend
npm install
cp .env.local.example .env.local
# Set NEXT_PUBLIC_API_URL=http://localhost:8000, NEXT_PUBLIC_SCALEKIT_*, NEXT_PUBLIC_SCALEKIT_ORGANIZATION_ID
npm run dev
```

## How to view the frontend

1. Start the frontend: `cd frontend` then `npm run dev`.
2. Open in the browser: **http://localhost:3001** (or **http://localhost:3000** if port 3001 is in use).
3. Sign in: on the home page click **Log in** (do not open `/callback` directly).
4. After login you’ll be on **http://localhost:3001/app** (upload, process, chat).

## Environment Variables

### Backend (.env)

| Variable | Description |
|----------|-------------|
| `GRAPH_DATABASE_PROVIDER` | `neo4j` |
| `GRAPH_DATABASE_URL` | Neo4j URI (e.g. `neo4j+s://xxx.databases.neo4j.io`) |
| `GRAPH_DATABASE_USERNAME` | Neo4j user |
| `GRAPH_DATABASE_PASSWORD` | Neo4j password |
| `SCALEKIT_JWKS_URL` | `https://<your-app>.scalekit.cloud/keys` or your Scalekit JWKS URL |
| `SCALEKIT_AUDIENCE` | Optional JWT audience |
| `LLM_PROVIDER` | `ollama` or `openai` |
| `LLM_MODEL` | e.g. `llama3.2` |
| `EMBEDDING_PROVIDER` | `ollama` or other |
| `ENABLE_BACKEND_ACCESS_CONTROL` | `true` for multi-tenant (dataset per user) |

### Frontend (.env.local)

| Variable | Description |
|----------|-------------|
| `NEXT_PUBLIC_API_URL` | Backend URL (e.g. `http://localhost:8000`) |
| `NEXT_PUBLIC_SCALEKIT_*` | Scalekit client config (per Scalekit docs) |

## Usage

1. Log in via Scalekit (frontend).
2. Upload documents (PDF/text) — stored per user dataset.
3. Run “Process” (cognify) to build graph + vectors in Neo4j.
4. Chat with the agent; it uses search + LLM to answer from your docs.

## Testing

For a **step-by-step process** to get every credential and where to put it, see **[CREDENTIALS-FULL-PROCESS.md](./CREDENTIALS-FULL-PROCESS.md)**. For a testing checklist, see **[TESTING-CREDENTIALS.md](./TESTING-CREDENTIALS.md)**. Summary:

- **Required:** Neo4j (Aura or local), Ollama (or LiteLLM) for LLM + embeddings.
- **Optional:** Redis (session cache), Scalekit (needed for UI login), LiteLLM (if not using Ollama).

## Project Structure

```
agent-framework-ui/
├── README.md
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── auth_scalekit.py
│   │   ├── cognee_config.py
│   │   ├── agent.py
│   │   └── routes/
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── app/
    │   ├── components/
    │   └── lib/
    ├── package.json
    └── .env.local.example
```
