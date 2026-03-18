# Where to Get the Scalekit Environment URL

Use this to fix **"Scalekit not configured"** and **"Invalid domain in request"**.

---

## 1. Open the Scalekit dashboard

Go to: **https://app.scalekit.com** and log in.

---

## 2. Find the Environment URL

Try these in order:

### Option A — Settings → Environments

1. In the left sidebar, click **Settings** (gear icon).
2. Click **Environments**.
3. You’ll see one or more environments (e.g. Development, Production).
4. Click an environment or open its details.
5. Copy the **Environment URL** (e.g. `https://xxxxx.scalekit.cloud`). That’s the value for `NEXT_PUBLIC_SCALEKIT_ENVIRONMENT_URL`.

### Option B — Environment selector (top-right)

1. In the **top-right** of the dashboard, use the **environment selector** (dropdown that shows the current environment name).
2. Open it and check if the **URL** for that environment is shown (e.g. in a tooltip or in a “Copy URL” / “Environment URL” link).
3. If not, switch to **Settings → Environments** and copy the URL of the selected environment as in Option A.

### Option C — From the browser address bar (sometimes)

1. When you’re inside an environment, the dashboard sometimes loads from that environment’s domain.
2. Check the browser URL; it might look like `https://app.scalekit.com/...` or redirect to something like `https://<env-id>.scalekit.cloud`. If you see a `*.scalekit.cloud` URL, the **base** (e.g. `https://xxxxx.scalekit.cloud`) is your Environment URL.

### Option D — Developers / API / SDK section

1. In the left sidebar, look for **Developers**, **API**, or **SDK** / **Integration**.
2. Open it and look for **Environment URL**, **Base URL**, or **FSA Environment URL**.
3. Copy that full URL (e.g. `https://xxxxx.scalekit.cloud`).

---

## 3. Put it in your app

**Frontend** — in `frontend/.env.local`:

```env
NEXT_PUBLIC_SCALEKIT_ENVIRONMENT_URL=https://xxxxx.scalekit.cloud
```

Replace `https://xxxxx.scalekit.cloud` with the URL you copied. There must be **no** `YOUR_ENVIRONMENT` in the value.

**Backend** — in `backend/.env`:

```env
SCALEKIT_JWKS_URL=https://xxxxx.scalekit.cloud/keys
```

Use the **same** base URL with `/keys` at the end.

---

## 4. Add the redirect URI in Scalekit

1. In the dashboard left sidebar, go to **Applications** (or **Authentication** → **Applications**).
2. Open **Default Client** (the one with Client ID `skc_115487559903151370`).
3. Find **Redirect URIs** or **Allowed callback URLs**.
4. Add: **`http://localhost:3001/callback`** (or `http://localhost:3000/callback` if your app runs on port 3000).
5. Save.

---

## 5. Restart

- Restart the frontend: stop with Ctrl+C, then `npm run dev`.
- Restart the backend if you changed `backend/.env`.

Then try **Log in** again. The "Invalid domain in request" / "Scalekit not configured" message should go away once the real Environment URL is set and the redirect URI is added.
