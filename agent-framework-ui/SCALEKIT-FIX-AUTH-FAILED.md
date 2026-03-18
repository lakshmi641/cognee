# Fix "Sign-in failed" (auth_failed) with Scalekit

## "Need additional details to initiate SSO" (organization_id, connection_id, domain)

If the error says **"Need additional details to initiate SSO. At least one of: (organization_id, external_id, connection_id, domain)"**:

1. Open **https://app.scalekit.com** → your app (julleyonline) → **Organizations**.
2. Click your organization (or create one).
3. Copy the **Organization ID** (e.g. `org_xxxxxxxxxxxxx`).
4. In **`frontend/.env.local`** set:
   ```env
   NEXT_PUBLIC_SCALEKIT_ORGANIZATION_ID=org_xxxxxxxxxxxxx
   ```
5. Restart the frontend (`npm run dev`) and try **Log in** again.

Optionally you can use **Connection ID** instead: get it from Scalekit → **Connections** (or your org’s SSO connection) and set `NEXT_PUBLIC_SCALEKIT_CONNECTION_ID=conn_xxx` in `.env.local`.

---

## "No matching state found in storage"

This means the OAuth `state` (and PKCE data) stored when you clicked **Log in** was not found when the callback page loaded—usually because the callback opened in a **different tab** or storage was cleared during the redirect.

**Fix:**

1. **One tab only** — Click **Log in** on the home page, sign in at Scalekit, and let the browser redirect you back in the **same tab**. Do not copy the callback URL or open it in a new tab.
2. **App change** — The app now uses **localStorage** instead of sessionStorage for auth state so it persists across the redirect. Restart the frontend (`npm run dev`), then try **Log in** again in a single tab.
3. If it still happens, try a different browser or disable extensions that clear storage on redirect.

---

## "Failed to process authentication callback"

This happens when the app receives the OAuth `code` from Scalekit but the **token exchange** (code for tokens) fails.

**Do this:**

1. **Same tab** — Click **Log in** and complete the whole flow in the **same browser tab**. Do not open the callback URL in a new tab or copy it to another window (PKCE `code_verifier` is stored in the tab that started login).
2. **Callback URL** — In Scalekit → **Applications** → Default Client → **Allowed callback URLs**, ensure **`http://localhost:3001/callback`** is listed **exactly** (no trailing slash, port 3001).
3. **Application type** — The client should be **Web Application** or **SPA** (public client). If it is "Confidential", the browser cannot complete token exchange without a secret; switch to Public/SPA or do token exchange on your backend.
4. **Auth Logs** — In Scalekit dashboard open **Auth Logs**, filter by **Failure**, and check the error for the failed attempt (e.g. `invalid_grant`, `redirect_uri_mismatch`).
5. **Retry** — Close any extra tabs, go to **http://localhost:3001**, click **Log in**, sign in, and let the redirect complete in the same tab.

---

## Other fixes (callback URL, initiate-login URL, etc.)

Your **Allowed callback URLs** already include `http://localhost:3001/callback`. If sign-in still fails for other reasons, do the following in the Scalekit dashboard.

---

## 1. Set Initiate-login URL (fix wrong value)

**Initiate-login URL** = the page in your app where login is started (user clicks “Log in” and gets sent to Scalekit). It must **not** be the callback URL.

- In **Applications** → your client.
- Find **Initiate-login URL**.
- **Current (wrong):** `http://localhost:3000/auth/callback` — that’s a callback URL.
- **Set to:** **`http://localhost:3001`** (your app’s origin, where you open the app and click Log in). No path, no trailing slash.
- Save.

---

## 2. Add Post-logout URL

So logout can redirect back to your app.

- In the same client settings, find **Post-logout URLs**.
- Add: **`http://localhost:3001`**.
- Save.

---

## 3. Check application type and client

- Ensure the client is a **Web Application** or **Single Page Application (SPA)** (not “Backend / Machine”).
- Ensure you’re editing the client that has Client ID **`skc_64040671400494596`** and that it belongs to the **julleyonline.scalekit.dev** environment.

---

## 4. Try in a clean browser state

State/cookies can break the callback.

- Open an **Incognito/Private** window (or another browser).
- Go to **http://localhost:3001**.
- Click **Log in** again.

---

## 5. Confirm URLs match exactly

| Setting              | In Scalekit dashboard      | In `frontend/.env.local`        |
|----------------------|----------------------------|---------------------------------|
| Callback             | `http://localhost:3001/callback` | `NEXT_PUBLIC_SCALEKIT_REDIRECT_URI=http://localhost:3001/callback` |
| Post-logout          | `http://localhost:3001`    | `NEXT_PUBLIC_SCALEKIT_POST_LOGOUT_REDIRECT_URI=http://localhost:3001` |
| Initiate-login (optional) | `http://localhost:3001` | — |

No trailing slashes; same port (3001) as in the browser.

---

## 6. If it still fails

- Note the **exact error message** shown on the red “Sign-in failed” box (or in the URL as `&msg=...`).
- In the browser, when you’re redirected to Scalekit to log in, check the address bar: does the `redirect_uri` query parameter show `http://localhost:3001/callback`?
- In Scalekit dashboard, check for **Allowed origins**, **CORS**, or **Web origins** and add **`http://localhost:3001`** if present.
