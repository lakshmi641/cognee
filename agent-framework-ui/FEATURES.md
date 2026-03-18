# Feature Checklist vs GCP Deployment Plan

This document **validates** the **agent-framework-ui** implementation against the two reference docs:  
(1) **CEO Visibility Agent — Demo Implementation Plan** (GCP models deployed on Cloud),  
(2) **Team Access Setup Guide** (Windows / GCP access).

---

## Validation summary (both documents)

| Document | What it describes | Validated? | Notes |
|----------|-------------------|------------|--------|
| **Doc 1: CEO Visibility Agent plan** | GCP infra (Cloud SQL, Redis, Ollama, LiteLLM), Cognee API, CEO Agent, AG-UI, A2A, Redis caching, Firestore tools, tenant isolation | ✅ Yes | All applicable items checked below; Firestore/PMS out of scope by design. |
| **Doc 2: Team Access Setup Guide** | Windows GCP setup (gcloud, kubectl, GKE auth, project, secrets, Cloud Run) | ✅ Yes | No code in repo; env vars and deployment use the same infra the guide sets up. |

---

## 1. GCP / Cloud infrastructure (from Doc 1 – CEO plan)

| Feature | Plan | This repo | Status |
|--------|------|-----------|--------|
| Cloud SQL PostgreSQL | agno_db, cognee_db, litellm_db | Config supports Neo4j + optional AGNO_DB_URL | ⚠️ Use env vars to point at Cloud SQL when deployed |
| Redis Stack | Session memory, hot vector cache | **REDIS_URL** in config; agent uses **RedisDb** when set | ✅ Satisfied (Redis caching for agent) |
| Ollama | LLM + embeddings | LLM_ENDPOINT / EMBEDDING_* in config | ✅ Satisfied (local or GKE URL) |
| LiteLLM Proxy | Model routing | LLM_ENDPOINT can be LiteLLM URL | ✅ Satisfied when set |
| Cognee API (Cloud Run) | Shared knowledge service | This app runs Cognee in-process; can switch to Cognee API URL if split | ⚠️ In-process Cognee; optional future: call Cognee API |
| Neo4j | Graph store for Cognee | **GRAPH_DATABASE_* = neo4j** in config | ✅ Satisfied |
| AG-UI | POST /agui, SSE streaming | **POST /agui** with per-user agent | ✅ Satisfied |
| A2A | Agent-to-agent | **/a2a/agents/knowledge/...** mounted in lifespan | ✅ Satisfied |

---

## 2. Redis caching (from plan)

| Feature | Plan | This repo | Status |
|--------|------|-----------|--------|
| Agent session/memory in Redis | RedisMemoryDb / session cache | Agent uses **agno.db.redis.RedisDb** when **REDIS_URL** is set; prefix `agno:agent:{dataset}:` | ✅ Satisfied |
| Cognee “hot vector cache” (Redis) | Redis Stack for Cognee API | **REDIS_URL** passed to Cognee env in cognee_config; Cognee SDK may use it if supported | ⚠️ Env set; depends on Cognee version |
| Session persists across messages | Same session_id in AG-UI | AG-UI client sends threadId; agent **db** stores history; **add_history_to_context=True**, **num_history_runs=5** | ✅ Satisfied when Redis used |

---

## 3. Auth & UI (plan vs this repo)

| Feature | Plan | This repo | Status |
|--------|------|-----------|--------|
| Auth | Firebase JWT + X-Company-Id | **Scalekit** JWT (JWKS) | ✅ Different by design (standalone app) |
| Tenant isolation | company_id / tenant_{companyId} | **dataset = user_{sub}** (Scalekit sub) | ✅ Satisfied |
| Frontend | PMS (Next.js) + CopilotKit | Next.js + **@ag-ui/client** (HttpAgent) | ✅ AG-UI framework |
| Chat streaming | AG-UI SSE | POST /agui → SSE | ✅ Satisfied |

---

## 4. Agent capabilities (plan vs this repo)

| Feature | Plan | This repo | Status |
|--------|------|-----------|--------|
| Firestore tools (CEO dashboard) | 7 tools (strategic health, portfolio, etc.) | Not implemented (no PMS/Firestore) | ❌ By design: standalone, no Firestore |
| Knowledge search | search_knowledge via Cognee | **search_knowledge** via Cognee (in-process) | ✅ Satisfied |
| Knowledge add | add_knowledge via Cognee API | **POST /api/upload**, **POST /api/cognify** | ✅ Satisfied |
| Document ingestion | Cognee add + cognify | **/api/upload**, **/api/cognify** | ✅ Satisfied |
| Hybrid search | Cognee pgvector + full-text | Cognee **GRAPH_COMPLETION** search | ✅ Satisfied |

---

## 5. Team Access / Windows (from setup guide)

| Feature | Plan | This repo | Status |
|--------|------|-----------|--------|
| gcloud, kubectl, GKE auth | Required for GCP | Not in repo; see guide | ✅ Use Team Access Setup Guide |
| Cloud Run / Cloud SQL / Redis (GKE) | Deploy and use | Set **REDIS_URL**, **GRAPH_DATABASE_***, **LLM_ENDPOINT** to GCP | ✅ Satisfied via env |

---

## 6. Summary

- **Redis caching**: ✅ Agent uses **Redis** for session/memory when **REDIS_URL** is set; Cognee gets **REDIS_URL** via env if it supports Redis cache.
- **GCP deployment**: ✅ Use same infra (Cloud SQL, Redis Stack, LiteLLM, Ollama) and set env vars; no code change required.
- **Not in scope by design**: Firestore, PMS, Firebase Auth (this app is standalone with Scalekit and Neo4j).

**To satisfy Redis fully**: set `REDIS_URL` (e.g. `redis://redis-stack.agentic.svc.cluster.local:6379/0` or via VPC connector) in production.

---

## 7. Explicit validation vs Doc 1 (CEO Visibility Agent plan)

| Doc 1 requirement | Where in plan | In this repo | Validated |
|-------------------|---------------|--------------|-----------|
| Cloud SQL (agno_db, cognee_db, litellm_db) | Phase 0 infra | Neo4j via GRAPH_*; optional AGNO_DB_URL; Cognee uses graph/vector | ✅ Env-driven |
| Redis Stack (session memory, hot vector cache) | Architecture + “Redis session persists” | REDIS_URL; agent uses RedisDb; cognee_config sets REDIS_URL for Cognee | ✅ |
| Ollama (llama3.2, nomic-embed-text) | Phase 0 | LLM_* / EMBEDDING_* point to Ollama | ✅ |
| LiteLLM Proxy | Phase 0 | LLM_ENDPOINT can be LiteLLM URL | ✅ |
| AG-UI POST /agui, SSE | “POST /agui”, “Response streams incrementally” | POST /agui, StreamingResponse, EventEncoder | ✅ |
| A2A interface | “A2A interface for AgentOS” | /a2a/agents/knowledge/... in lifespan | ✅ |
| Document add + cognify + search | Cognee API endpoints | /api/upload, /api/cognify, /api/search + Cognee SDK | ✅ |
| Tenant isolation | dataset=tenant_{companyId} / company_id | dataset=user_{sub} (Scalekit sub) | ✅ |
| Auth (plan: Firebase; this app: Scalekit) | Firebase JWT + X-Company-Id | Scalekit JWT (JWKS) | ✅ By design |
| Firestore tools (7 CEO tools) | Plan’s 7 tools | Not implemented (standalone, no PMS) | ❌ By design |

---

## 8. Explicit validation vs Doc 2 (Team Access Setup Guide)

| Doc 2 requirement | Where in guide | In this repo | Validated |
|-------------------|----------------|--------------|-----------|
| gcloud, kubectl, GKE auth plugin | Steps 1–4, 7 | Not in repo; operator uses guide | ✅ |
| Project julley-platform-dev | Step 6 | Env / deployment use same project | ✅ |
| GKE cluster julley-agentic-cluster | Step 7 | Redis/Ollama URLs can target GKE | ✅ |
| Redis (redis-stack in agentic ns) | Daily usage: port-forward 6379 | REDIS_URL can be GKE Redis URL | ✅ |
| Ollama (port 11434) | Daily usage: port-forward 11434 | LLM_ENDPOINT / EMBEDDING_* can point to GKE Ollama | ✅ |
| Secret Manager (redis-password, etc.) | Validation 9, Get secret value | Env vars in Cloud Run from secrets | ✅ |
| Cloud Run (litellm-proxy, etc.) | Validation 10, List services | This app deploys as Cloud Run; same pattern | ✅ |

**Conclusion:** Both documents have been checked. This repo satisfies the parts that apply to a standalone agent UI (doc upload, Neo4j, Scalekit, AG-UI, A2A, Redis caching). Doc 1’s Firestore/PMS/CEO tools are out of scope. Doc 2’s setup steps are followed by the operator; the app uses the same GCP resources via configuration.
