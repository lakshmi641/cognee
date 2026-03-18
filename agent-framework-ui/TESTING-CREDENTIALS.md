# Credentials & Setup for Testing All Components

**For a step-by-step “full process” (get each credential and where to put it), see [CREDENTIALS-FULL-PROCESS.md](./CREDENTIALS-FULL-PROCESS.md).**

Use this checklist to test the full stack. **Required** = must have to run that part. **Optional** = can skip or use defaults.

---

## 1. Neo4j (required for Cognee graph)

| Item | What you need |
|------|----------------|
| **Required?** | Yes — upload/cognify/search and chat all use Neo4j. |
| **Credentials** | `GRAPH_DATABASE_URL`, `GRAPH_DATABASE_USERNAME`, `GRAPH_DATABASE_PASSWORD`. |

**Options:**

- **Neo4j Aura (cloud, free tier)**  
  1. Go to [neo4j.com/cloud/aura](https://neo4j.com/cloud/aura).  
  2. Create account → Create database (free).  
  3. Copy connection URI (e.g. `neo4j+s://xxxx.databases.neo4j.io`), username (usually `neo4j`), and password.  
  4. In backend `.env`:  
     `GRAPH_DATABASE_URL=<uri>`  
     `GRAPH_DATABASE_USERNAME=neo4j`  
     `GRAPH_DATABASE_PASSWORD=<password>`  

- **Neo4j Desktop / local**  
  1. Install [Neo4j Desktop](https://neo4j.com/download/).  
  2. Create a local DB, start it.  
  3. Use URI `neo4j://localhost:7687`, username `neo4j`, and the password you set.  
  4. Put those in backend `.env` as above.  

- **Docker**  
  `docker run -d -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/yourpassword neo4j`  
  Then `GRAPH_DATABASE_URL=neo4j://localhost:7687`, `GRAPH_DATABASE_USERNAME=neo4j`, `GRAPH_DATABASE_PASSWORD=yourpassword`.

---

## 2. LLM + Embeddings (Ollama or LiteLLM)

| Item | What you need |
|------|----------------|
| **Required?** | Yes — agent chat and Cognee (cognify/search) need an LLM and embeddings. |
| **Credentials** | For **Ollama**: none. For **LiteLLM**: API key if the proxy requires it. |

**Option A — Ollama (easiest for local test)**

- Install: [ollama.com](https://ollama.com).  
- Run: `ollama pull llama3.2` and `ollama pull nomic-embed-text`.  
- No API key. Backend `.env`:  
  `LLM_PROVIDER=ollama`  
  `LLM_MODEL=llama3.2`  
  `LLM_ENDPOINT=http://localhost:11434/v1`  
  `LLM_API_KEY=ollama`  
  `EMBEDDING_PROVIDER=ollama`  
  `EMBEDDING_MODEL=nomic-embed-text`  
  `EMBEDDING_ENDPOINT=http://localhost:11434/api/embed`  
  `EMBEDDING_DIMENSIONS=768`  

**Option B — LiteLLM (e.g. GCP)**

- Use your LiteLLM proxy URL and, if required, API key.  
- Backend `.env`:  
  `LLM_ENDPOINT=https://your-litellm-proxy.run.app/v1`  
  `LLM_API_KEY=<litellm-master-key or proxy key>`  
  Set `LLM_MODEL` to a model your proxy exposes (e.g. `gemini-flash`, `llama3.2`).  
- Embeddings: if proxy exposes an embeddings endpoint, set `EMBEDDING_*` to that; otherwise Cognee may need Ollama or another embedding service.

---

## 3. Redis (optional)

| Item | What you need |
|------|----------------|
| **Required?** | No — agent works without it; with it you get session/memory cache. |
| **Credentials** | Usually just a URL; password only if your Redis has one. |

**Local:**

- **Docker:** `docker run -d -p 6379:6379 redis`  
  Then `REDIS_URL=redis://localhost:6379/0`.  
- **Windows:** Install Redis or use WSL/Docker. Same URL.  

**GCP (from your plan):**

- Redis Stack on GKE: get URL (e.g. `redis://redis-stack.agentic.svc.cluster.local:6379/0`) and password from secrets.  
  `REDIS_URL=redis://:YOUR_PASSWORD@redis-stack.agentic.svc.cluster.local:6379/0`  

Leave `REDIS_URL` empty if you don’t want to test Redis.

---

## 4. Scalekit (optional for “all components” auth)

| Item | What you need |
|------|----------------|
| **Required?** | No for backend-only tests. Yes if you want to test login and protected UI. |
| **Credentials** | Scalekit app: Environment URL, Client ID, JWKS URL; backend needs JWKS for JWT verification. |

**To get them:**

1. Sign up at [scalekit.com](https://scalekit.com).  
2. Create an app/environment.  
3. Get **Environment URL** (e.g. `https://your-tenant.scalekit.cloud`).  
4. Create an OAuth client; get **Client ID**.  
5. **JWKS URL** is usually `https://<environment-url>/keys` (see Scalekit docs).  
6. Backend `.env`:  
   `SCALEKIT_JWKS_URL=https://your-tenant.scalekit.cloud/keys`  
   (and optionally `SCALEKIT_AUDIENCE`, `SCALEKIT_ISSUER` if you use them).  
7. Frontend `.env.local`:  
   `NEXT_PUBLIC_SCALEKIT_ENVIRONMENT_URL=...`  
   `NEXT_PUBLIC_SCALEKIT_CLIENT_ID=...`  
   `NEXT_PUBLIC_SCALEKIT_REDIRECT_URI=http://localhost:3000/callback`  
   `NEXT_PUBLIC_SCALEKIT_POST_LOGOUT_REDIRECT_URI=http://localhost:3000`  

**Testing without Scalekit:**  
If you leave `SCALEKIT_JWKS_URL` empty, the backend will still require a Bearer token on protected routes and will reject requests (401). To test upload/cognify/search/chat without real login, you’d need a small dev bypass (e.g. optional auth or a test token). That’s not in the repo by default.

---

## 5. LiteLLM (only if you use it instead of Ollama)

| Item | What you need |
|------|----------------|
| **Required?** | No — only if you point the app at LiteLLM for LLM/embeddings. |
| **Credentials** | LiteLLM proxy URL and, if the proxy requires auth, an API key (e.g. `litellm-master-key`). |

- Backend: set `LLM_ENDPOINT` and `LLM_API_KEY` (and embedding vars if LiteLLM serves embeddings).  
- No separate “LiteLLM credentials” doc needed beyond that; key usually comes from your team or GCP Secret Manager.

---

## 6. Quick “minimal” test (no Scalekit, no Redis)

So you can test **all core components** (Neo4j + LLM + embeddings + upload + cognify + search + chat) with minimal credentials:

1. **Neo4j** — Aura free or local (see above). Set `GRAPH_DATABASE_*` in backend `.env`.  
2. **Ollama** — install, pull `llama3.2` and `nomic-embed-text`. Keep default `LLM_*` and `EMBEDDING_*` in `.env`.  
3. **Scalekit** — leave `SCALEKIT_JWKS_URL` empty. You’ll get 401 on protected routes unless you add a dev bypass.  
4. **Redis** — leave `REDIS_URL` empty.  

To actually **hit the UI** (upload, process, chat) without Scalekit, you’d need either:

- A **dev bypass**: e.g. if `SCALEKIT_JWKS_URL` is empty, treat a special header (e.g. `X-Dev-User: test`) as authenticated and use a fixed `sub` for dataset, or  
- A **minimal Scalekit app** and the credentials above so you can log in.

---

## 7. Summary table

| Component   | Required to test app? | Credentials / setup |
|------------|------------------------|----------------------|
| **Neo4j**  | Yes                    | Aura or local: URI, username, password. |
| **Ollama** | Yes (for default config) | Install + pull models; no key. |
| **LiteLLM**| No (optional)         | Proxy URL + API key if you use it. |
| **Redis**  | No                    | URL (and password if set). |
| **Scalekit** | No (but needed for UI login) | Env URL, Client ID, JWKS URL; frontend env vars. |

---

## 8. Order to test

1. **Backend only (no auth bypass):**  
   Neo4j + Ollama. Call APIs with a valid Scalekit JWT (or add a dev bypass and use a test token).  
2. **Full UI:**  
   Add Scalekit credentials (backend + frontend) so you can log in, then: Upload → Process → Chat.  
3. **Session/memory:**  
   Set `REDIS_URL` and restart backend; chat again and verify history is kept.  
4. **LiteLLM (optional):**  
   Point `LLM_*` at your proxy and use its API key; run the same flow.

If you want, I can add a **dev bypass** (e.g. when `SCALEKIT_JWKS_URL` is empty, accept `X-Dev-User: test` and use dataset `user_test`) so you can test all components without Scalekit credentials.
