# Why "No matching state found in storage" Happens

## What the flow does

1. **You click Log in**  
   The app creates a random **state** (and PKCE **code_verifier**), saves them in the browser (localStorage under keys like `oidc.xxx`), then redirects you to Scalekit with that `state` in the URL.

2. **You sign in at Scalekit**  
   Scalekit redirects you back to:  
   `http://localhost:3001/callback?code=...&state=...`

3. **Callback runs**  
   The app reads `state` from the URL and looks it up in localStorage. It must find the **same** state (and code_verifier) that was stored in step 1. If it finds it, it exchanges `code` for tokens and you’re logged in. If not → **"No matching state found in storage"**.

So the error means: **the state that was stored when you left is not there when you come back.**

---

## Why the stored state can be missing

| Cause | What happens |
|-------|-------------------------------|
| **Different tab** | You opened the callback URL in a new tab. Storage is per-tab for some cases; the new tab doesn’t have the state the first tab saved. |
| **Storage cleared** | An extension, “clear on exit”, or browser privacy feature cleared localStorage for localhost between step 1 and step 3. |
| **Copy/paste callback URL** | You copied the callback URL and opened it in another window or later. That load has no stored state for that `state` value. |
| **Redirect not in same tab** | You used “Open in new tab” on a link during login, so the return redirect landed in a different tab that never stored the state. |
| **Stale state** | An old login attempt left state in storage; a new attempt wrote different state. Clearing old state before each login (which the app now does) avoids mix-ups. |

So the issue is not Scalekit or the callback URL itself; it’s that **the browser tab that receives the callback must be the same one that started login and wrote the state.**

---

## What to do

1. **One tab, one flow**  
   Open **http://localhost:3001** → click **Log in** → sign in at Scalekit → let the browser **redirect you back in that same tab**. Do not open the callback URL in another tab or paste it elsewhere.

2. **No “Open in new tab”**  
   When you’re on Scalekit, use the normal “Continue” / “Sign in” so the redirect goes back in the same tab. Don’t right‑click and “Open link in new tab” for the return URL.

3. **Reduce interference**  
   Try in **Chrome Incognito** (or another browser) with extensions disabled so nothing clears or partitions storage.

4. **Restart and retry**  
   Restart the frontend (`npm run dev`). On the home page, click **Log in** once and complete the whole flow in that single tab.

The app already clears old auth state before each login and uses **localStorage** so state survives the redirect. If you still see the error, it’s almost always because the callback was opened in a different tab or after storage was cleared.
