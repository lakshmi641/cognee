# Full Process: Get Every Credential & Where to Put It

Follow these steps in order. At the end you’ll have a complete `backend/.env` and `frontend/.env.local` ready to run the app.

---

## Step 0: Create env files (do this first)

```powershell
cd c:\Users\Lakshmi S\cognee\agent-framework-ui\backend
copy .env.example .env

cd c:\Users\Lakshmi S\cognee\agent-framework-ui\frontend
copy .env.local.example .env.local
```

Then open:

- `agent-framework-ui\backend\.env`
- `agent-framework-ui\frontend\.env.local`

You will fill these in as you get each credential below.

---

## 1. Neo4j (required)

**What you get:** `GRAPH_DATABASE_URL`, `GRAPH_DATABASE_USERNAME`, `GRAPH_DATABASE_PASSWORD`  
**Where you put it:** `backend/.env` only.

### Option A — Neo4j Aura (cloud, free)

1. Open: **https://neo4j.com/cloud/aura/**
2. Click **Sign up** (or **Log in** if you have an account).
3. After login, click **New Instance** → **Free** (or **Create a free database**).
4. Choose a name and region; set a **password** and **save it**.
5. Wait until the instance status is **Running**.
6. Click the instance → **Connect** (or **Connection URI**).
7. Copy:
   - **Connection URI** (e.g. `neo4j+s://xxxxxxxx.databases.neo4j.io`)
   - **Username** (usually `neo4j`)
   - **Password** (the one you set in step 4)
8. In **backend `.env`**, set:

```env
GRAPH_DATABASE_PROVIDER=neo4j
GRAPH_DATABASE_URL=neo4j+s://YOUR_INSTANCE_ID.databases.neo4j.io
GRAPH_DATABASE_USERNAME=neo4j
GRAPH_DATABASE_PASSWORD=YOUR_SAVED_PASSWORD
```

Replace `YOUR_INSTANCE_ID` and `YOUR_SAVED_PASSWORD` with the real values.

### Option B — Neo4j with Docker (local)

1. In a terminal:

```powershell
docker run -d -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/YourPassword123 neo4j
```

Replace `YourPassword123` with a password you choose.

2. In **backend `.env`**:

```env
GRAPH_DATABASE_PROVIDER=neo4j
GRAPH_DATABASE_URL=neo4j://localhost:7687
GRAPH_DATABASE_USERNAME=neo4j
GRAPH_DATABASE_PASSWORD=YourPassword123
```

---

## 2. Ollama — LLM + Embeddings (required for default setup)

**What you get:** Nothing secret; you just install and pull models.  
**Where you put it:** `backend/.env` (values are already in `.env.example`).

**Full process:**

1. Install Ollama: **https://ollama.com** → download and install for Windows.
2. Open a terminal and run:

```powershell
ollama pull llama3.2
ollama pull nomic-embed-text
```

3. In **backend `.env`**, ensure these lines exist (they’re in the example):

```env
LLM_PROVIDER=ollama
LLM_MODEL=llama3.2
LLM_ENDPOINT=http://localhost:11434/v1
LLM_API_KEY=ollama

EMBEDDING_PROVIDER=ollama
EMBEDDING_MODEL=nomic-embed-text
EMBEDDING_ENDPOINT=http://localhost:11434/api/embed
EMBEDDING_DIMENSIONS=768
```

No credentials to “get”; just install + pull, then keep these env vars.

---

## 3. Redis (optional)

**What you get:** A Redis URL (and password only if you set one).  
**Where you put it:** `backend/.env` only.

**Full process — local with Docker:**

1. Run:

```powershell
docker run -d -p 6379:6379 --name redis redis
```

2. In **backend `.env`**:

```env
REDIS_URL=redis://localhost:6379/0
```

If you don’t want to use Redis, leave it empty or comment it out:

```env
# REDIS_URL=
```

---

## 4. Scalekit (needed for UI login)

**What you get:** Environment URL, Client ID, JWKS URL (and optionally Audience/Issuer).  
**Where you put it:** `backend/.env` + `frontend/.env.local`.

**Full process:**

1. Go to **https://scalekit.com** and sign up / log in.
2. Create an **Organization** and **App** if you don’t have one.
3. Open your **App** → **Environments** (e.g. Development or Production).
4. Copy the **Environment URL** (e.g. `https://xxxxx.scalekit.cloud`).
5. In the same app, go to **Authentication** or **Connections** and set up a sign-in method (e.g. Email/Password or Google).
6. Go to **Applications** (or **OAuth / OIDC clients**) and **Create** a new client:
   - **Application type:** Single Page Application (SPA) or Web.
   - **Redirect URI(s):** add `http://localhost:3000/callback`.
   - **Post-logout redirect:** `http://localhost:3000` (if the UI has it).
7. After creating, copy the **Client ID**.
8. JWKS URL is usually: `https://<your-environment-url>/keys`  
   Example: if Environment URL is `https://myapp.scalekit.cloud`, then JWKS URL is `https://myapp.scalekit.cloud/keys`.  
   (Check Scalekit docs for your tenant; some show it under **API** or **JWT**.)
9. **Backend `.env`**:

```env
SCALEKIT_JWKS_URL=https://YOUR_ENVIRONMENT_URL/keys
SCALEKIT_AUDIENCE=
SCALEKIT_ISSUER=
```

Replace `YOUR_ENVIRONMENT_URL` with the host from step 4 (e.g. `myapp.scalekit.cloud`). Leave `SCALEKIT_AUDIENCE` and `SCALEKIT_ISSUER` empty unless Scalekit tells you to set them.

10. **Frontend `.env.local`**:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SCALEKIT_ENVIRONMENT_URL=https://YOUR_ENVIRONMENT_URL
NEXT_PUBLIC_SCALEKIT_CLIENT_ID=YOUR_CLIENT_ID
NEXT_PUBLIC_SCALEKIT_REDIRECT_URI=http://localhost:3000/callback
NEXT_PUBLIC_SCALEKIT_POST_LOGOUT_REDIRECT_URI=http://localhost:3000
```

Replace `YOUR_ENVIRONMENT_URL` and `YOUR_CLIENT_ID` with the values from steps 4 and 7.

---

## 5. LiteLLM (optional — only if you’re not using Ollama)

**What you get:** Proxy base URL and, if required, an API key.  
**Where you put it:** `backend/.env` only.

**Full process:**

1. Get from your team or GCP:
   - **LiteLLM proxy URL** (e.g. `https://litellm-xxx.run.app` or `http://localhost:4000`).
   - **API key** (if the proxy is protected), e.g. `sk-xxx` or a master key.
2. In **backend `.env`**, override LLM (and embeddings if your proxy has them):

```env
LLM_PROVIDER=openai
LLM_MODEL=llama3.2
LLM_ENDPOINT=https://YOUR_LITELLM_PROXY_URL/v1
LLM_API_KEY=YOUR_LITELLM_API_KEY
```

If the proxy also serves embeddings:

```env
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_ENDPOINT=https://YOUR_LITELLM_PROXY_URL/v1/embeddings
EMBEDDING_DIMENSIONS=1536
```

(Use the model names and dimensions your LiteLLM proxy actually exposes.)

---

## 6. Final checklist: what goes where

**Backend `backend/.env`:**

| Variable | Where you got it |
|----------|------------------|
| `GRAPH_DATABASE_PROVIDER` | Set to `neo4j`. |
| `GRAPH_DATABASE_URL` | Neo4j Aura or Docker (Step 1). |
| `GRAPH_DATABASE_USERNAME` | Neo4j (Step 1). |
| `GRAPH_DATABASE_PASSWORD` | Neo4j (Step 1). |
| `SCALEKIT_JWKS_URL` | Scalekit env URL + `/keys` (Step 4). |
| `SCALEKIT_AUDIENCE` | Optional; from Scalekit. |
| `SCALEKIT_ISSUER` | Optional; from Scalekit. |
| `LLM_*` / `EMBEDDING_*` | Ollama (Step 2) or LiteLLM (Step 5). |
| `REDIS_URL` | Docker Redis (Step 3) or leave empty. |
| `DATASET_PREFIX`, `DEFAULT_DATASET` | Can keep defaults from `.env.example`. |

**Frontend `frontend/.env.local`:**

| Variable | Where you got it |
|----------|------------------|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000`. |
| `NEXT_PUBLIC_SCALEKIT_ENVIRONMENT_URL` | Scalekit (Step 4). |
| `NEXT_PUBLIC_SCALEKIT_CLIENT_ID` | Scalekit client (Step 4). |
| `NEXT_PUBLIC_SCALEKIT_REDIRECT_URI` | `http://localhost:3000/callback`. |
| `NEXT_PUBLIC_SCALEKIT_POST_LOGOUT_REDIRECT_URI` | `http://localhost:3000`. |

---

## 7. Run the app

1. Start Neo4j (Aura is already running; for Docker ensure the container is up).
2. Start Ollama (leave it running in the background).
3. (Optional) Start Redis: `docker start redis` if you use it.
4. Backend:

```powershell
cd c:\Users\Lakshmi S\cognee\agent-framework-ui\backend
.venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

5. Frontend (new terminal):

```powershell
cd c:\Users\Lakshmi S\cognee\agent-framework-ui\frontend
npm run dev
```

6. Open **http://localhost:3000** → log in with Scalekit → Upload → Process → Chat.

That’s the full process for every credential and where to put it.
