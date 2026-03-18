# Testing the Knowledge Agent

How to test the chat agent so it answers questions using your uploaded documents.

## Get the agent working (Gemini) — run order

1. **Terminal 1 — LiteLLM (no DB/Prisma):** From `backend`, activate venv, clear `DATABASE_URL` for this process, set `LITELLM_API_KEY`, run `python -m litellm.proxy.proxy_cli --config litellm_config.yaml --port 4000`. Leave running.
2. **Terminal 2 — Backend:** From `backend`, activate venv, run `uvicorn app.main:app --reload --port 8000`. Leave running.
3. **Frontend:** Open app → Log in → **Upload** a document → **Run cognify** → **Chat** and ask about the document.

If LiteLLM is not running, the wrong Python is used, or Prisma/DB is enabled, you may see: launcher error, Prisma errors (`No module named 'prisma'` / `prisma generate`), "Text too long" during cognify, or KnowledgeGraph validation errors. Use the backend venv, disable DB in `litellm_config.yaml` (see below), and run `python -m litellm.proxy.proxy_cli`.

---

## "Could not reach the API" / Backend not running?

If the app shows *Could not reach the API* (Upload, Run cognify, or Chat), **start or restart the backend**:

```powershell
cd "c:\Users\Lakshmi S\cognee\agent-framework-ui\backend"
.\.venv\Scripts\activate
$env:TOKENIZERS_PARALLELISM="false"
uvicorn app.main:app --reload --port 8000 --reload-exclude ".venv/*"
```

- Keep this terminal open. The backend must stay running for the frontend to work.
- `--reload-exclude ".venv/*"` reduces restarts when `.venv` changes (e.g. after `pip install`).
- If you use **LiteLLM + Gemini**, run LiteLLM on port 4000 in another terminal (see **Run LiteLLM (Gemini + embeddings)** below).

---

## Run LiteLLM on port 4000 (Gemini + embeddings)

The backend uses LiteLLM for both **chat** (Gemini 1.5 Pro) and **embeddings** (Gemini embedding) when `LITELLM_URL` and `LITELLM_API_KEY` are set in `backend/.env`. You must run the LiteLLM proxy so both work.

### Option A: Config file (recommended — chat + embeddings, no DB)

1. **Install in the backend venv** (once) so the same Python is used (avoids "Fatal error in launcher" from wrong Python):
   ```powershell
   cd "c:\Users\Lakshmi S\cognee\agent-framework-ui\backend"
   .\.venv\Scripts\activate
   pip install "litellm[proxy]"
   ```

2. **Disable LiteLLM DB/Prisma in config** (done once in `litellm_config.yaml`):
   ```yaml
   general_settings:
     disable_spend_logs: true
   ```

3. **Start LiteLLM** (leave this terminal open). Use **`python -m litellm.proxy.proxy_cli`** (package has no __main__). Venv’s Python runs it. Also clear `DATABASE_URL` for this process so LiteLLM doesn’t try to use Prisma:
   ```powershell
   cd "c:\Users\Lakshmi S\cognee\agent-framework-ui\backend"
   .\.venv\Scripts\activate
   Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
   $env:LITELLM_API_KEY = "YOUR_GEMINI_API_KEY"
   python -m litellm.proxy.proxy_cli --config litellm_config.yaml --port 4000
   ```
   Use the same key as in `backend/.env` (`LITELLM_API_KEY`).

4. Start the **backend** in a second terminal, then use the app (Upload → Run cognify → Chat). Order: **LiteLLM first**, then backend.

   **Alternative:** From `backend`, run `.\run_litellm.ps1` (loads `.env` and starts LiteLLM with the venv’s Python).

### Run cognify fails: KnowledgeGraph validation

If you see *nodes.0.type Field required* or *nodes.0.description Field required*, the LLM (Ollama) is returning incomplete JSON. Use LiteLLM + Gemini as above; the backend then sets LLM_PROVIDER=openai and Gemini returns valid structured output so cognify and chat work.

---

## Prerequisites

1. **Backend running**  
   From `agent-framework-ui/backend`:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

2. **LLM reachable**  
   - **Local Ollama:** Install [Ollama](https://ollama.com), then run:
     ```bash
     ollama run llama3.2
     ```
     Keep it running. In `backend/.env`: `LLM_ENDPOINT=http://localhost:11434/v1`, and leave `LITELLM_URL` commented out.
   - **Cloud:** Set `LLM_ENDPOINT` in `backend/.env` to your Ollama/OpenAI-compatible URL, or configure LiteLLM (see `ENV-CLOUD.md`).

3. **Neo4j**  
   Cognee uses Neo4j; ensure `GRAPH_DATABASE_*` in `backend/.env` are set and Neo4j is reachable.

4. **Logged in**  
   Use **Log in** in the app so you have a valid token. If chat returns 401, log out and log in again.

---

## Step-by-step test

1. **Open the app**  
   Frontend: e.g. `http://localhost:3001` → Log in → **Open app**.

2. **Upload content**  
   - Upload a small file (e.g. `.txt` or `.md`) **or** paste a few sentences in the text area, then click **Upload**.  
   - Wait for: `Uploaded to dataset: user_conn_...`.

3. **Build the knowledge graph**  
   - Click **Run cognify**.  
   - Wait for: `Done. Knowledge graph updated.`

4. **Ask in chat**  
   Examples:
   - “What is the main topic of my document?”
   - “Summarize what I uploaded.”
   - “What are the key points?”

   The agent should call the search tool and then reply in plain language.

---

## If you see: “The agent searched your documents but didn’t return a text answer”

This means the agent **did** run and the search tool was used, but the **LLM did not produce a normal text reply** (e.g. it only returned tool-call JSON). Common causes:

- **Ollama / llama3.2:** Some versions return tool-call structures as content and no follow-up text. Try:
  - **Rephrase:** e.g. “In one sentence, what is my document about?”
  - **Another model:** In `backend/.env` set `LLM_MODEL=llama3.1` (or another model you have) and restart the backend; then `ollama run llama3.1`.
  - **Update Ollama** so tool-calling and text response both work.

- **Empty or failed search:** If the graph has no (or little) content for your question, the model might still not answer well. Ensure **Run cognify** completed and you ask about something that’s in the uploaded text.

---

## Quick sanity checks

| Check | How |
|-------|-----|
| Backend up | `curl -s http://localhost:8000/agui/status` → `{"status":"available"}` |
| Ollama up | `curl -s http://localhost:11434/api/tags` (or your `LLM_ENDPOINT` host) |
| Models (LiteLLM) | Open `http://localhost:8000/agui/models` in browser (when using proxy) |

---

## ImportError: cannot import name 'is_offline_mode' from 'huggingface_hub'

If Upload or Run cognify returns **500** and the backend log shows this error, `transformers` and `huggingface_hub` are incompatible. Fix:

```powershell
cd agent-framework-ui\backend
.\.venv\Scripts\activate
pip install "transformers>=4.46.0" --upgrade
```

Then restart the backend. If `fastembed` reports a conflict with `huggingface_hub`, you can ignore it unless you use Fastembed for embeddings.

---

## Windows: PermissionError (CreateNamedPipe / WinError 5)

If the backend logs show many `PermissionError: [WinError 5] Access is denied` lines from `multiprocessing` / `CreateNamedPipe`, a dependency (e.g. Cognee/HuggingFace tokenizers) is trying to create worker processes and failing on Windows.

**What we do:** The app sets `TOKENIZERS_PARALLELISM=false` at startup so HuggingFace tokenizers don’t spawn workers. If you still see the error:

1. **Run the backend from a normal terminal** (PowerShell or CMD) **as your user** (not necessarily as Administrator). Avoid restricted or sandboxed environments if possible.
2. Set the env var yourself before starting uvicorn:
   ```powershell
   $env:TOKENIZERS_PARALLELISM="false"
   uvicorn app.main:app --reload --port 8000
   ```
3. If it persists, try running PowerShell **as Administrator** once to see if it’s a permissions issue, or use WSL for the backend.

---

## Testing without the UI (optional)

You can call the agent from the backend with a valid token:

```bash
# Get a token by logging in via the app, then from browser devtools → Application → Local Storage → agent_framework_backend_token (or use the token from the redirect URL after login).

curl -X POST http://localhost:8000/agui \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"id":"1","role":"user","content":"What is my document about?"}],"threadId":"test-thread-1"}'
```

You should see a stream of events. A successful run includes assistant content (or tool use followed by assistant content).
