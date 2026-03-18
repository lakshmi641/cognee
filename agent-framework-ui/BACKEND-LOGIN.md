# Backend login (fixes "No matching state" in browser)

Login can be done **via the backend** so OAuth state is stored on the server instead of in the browser. That avoids "No matching state found in storage" even when you use one tab.

## What to do

### 1. Add backend callback URL in Scalekit

In **Scalekit dashboard** → **Applications** → **Default Client** → **Allowed callback URLs**, add:

**`http://localhost:8000/auth/callback`**

Save.

### 2. Backend .env

Your `backend/.env` should already have:

- `SCALEKIT_JWKS_URL=https://julleyonline.scalekit.dev/keys`
- `SCALEKIT_CLIENT_ID=skc_64040671400494596`
- `SCALEKIT_ORGANIZATION_ID=org_64046308947656706`

### 3. Run backend and frontend

- **Backend:** `cd backend` → `uvicorn app.main:app --reload --port 8000`
- **Frontend:** `cd frontend` → `npm run dev` (runs on 3001)

### 4. Log in

1. Open **http://localhost:3001**
2. Click **Log in**
3. You are sent to the **backend** (`/auth/login`), then to Scalekit
4. Sign in at Scalekit; Scalekit redirects to **backend** `/auth/callback`
5. Backend exchanges the code for tokens and redirects to **frontend** `/callback?access_token=...&returnTo=/app`
6. Frontend stores the token and sends you to **/app**

No browser storage is used for OAuth state, so "No matching state" does not occur.
