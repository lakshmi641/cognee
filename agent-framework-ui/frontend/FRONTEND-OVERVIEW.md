# How the Frontend Looks

## Overall style
- **Dark theme**: background `#0f0f12`, text `#e4e4e7`, muted text `#a1a1aa`
- **Layout**: Centered content, max width 720px on the app page
- **Font**: System UI (system-ui, -apple-system, sans-serif)
- No component library — plain React + inline styles

---

## 1. Home page (`/`)

**Logged out:**
- Centered card (max-width 400px)
- Title: **Agent Framework**
- Short line: “Upload documents and chat with an AI agent over your knowledge. Sign in to continue.”
- Blue **Log in** button

**Logged in:**
- Title **Agent Framework** on the left
- Right: user name/email (muted) + **Log out** (outline button)
- Short line: “Upload documents, process them into a knowledge graph (Neo4j), and chat with the agent.”
- Blue **Open app →** link to `/app`

---

## 2. App page (`/app`)

Single scrollable page with a header and three sections.

**Header**
- Left: **Knowledge Agent**
- Right: **Home** link + **Log out** button (same style as home)

**Section 1 — Upload**
- Heading: **Upload**
- File input (accepts .txt, .md, .pdf)
- Textarea: “Or paste text here” (3 rows)
- Blue **Upload** button
- Under the button: status text (e.g. “Uploaded to dataset: user_xxx”) in muted gray

**Section 2 — Process**
- Heading: **Process**
- Muted line: “Build the knowledge graph (Neo4j) and vectors from your uploaded documents.”
- Green **Run cognify** button
- Status line below (e.g. “Done. Knowledge graph updated.”)

**Section 3 — Chat (AG-UI)**
- Heading: **Chat (AG-UI)**
- Muted line: “Streams via AG-UI protocol from the knowledge agent.”
- **Message area**: scrollable box (max height 320px), dark panel (`#18181b`), rounded corners
  - Empty: “Ask a question about your documents…”
  - Messages: each has a small “user” or “assistant” label; user messages on the right (gray bubble), assistant on the left (no bubble)
- Textarea: “Ask a question about your documents...” (2 rows)
- Purple **Send** button (shows “Thinking…” when loading)

---

## 3. Callback page (`/callback`)
- Used after Scalekit login
- Shows “Completing sign in…” then redirects to `/app`
- No real layout — just the loading text

---

## Visual summary

```
┌─────────────────────────────────────────────────────────┐
│  Knowledge Agent                    Home    Log out      │
├─────────────────────────────────────────────────────────┤
│  Upload                                                  │
│  ┌─────────────────────────────────────────────────────┐ │
│  │ [Choose file]  .txt, .md, .pdf                      │ │
│  └─────────────────────────────────────────────────────┘ │
│  ┌─────────────────────────────────────────────────────┐ │
│  │ Or paste text here                                  │ │
│  └─────────────────────────────────────────────────────┘ │
│  [ Upload ]   Uploaded to dataset: user_abc123           │
├─────────────────────────────────────────────────────────┤
│  Process                                                  │
│  Build the knowledge graph (Neo4j) and vectors...         │
│  [ Run cognify ]   Done. Knowledge graph updated.        │
├─────────────────────────────────────────────────────────┤
│  Chat (AG-UI)                                             │
│  Streams via AG-UI protocol from the knowledge agent.     │
│  ┌─────────────────────────────────────────────────────┐ │
│  │ user    What is in the document?                    │ │
│  │ assistant   The document describes...               │ │
│  └─────────────────────────────────────────────────────┘ │
│  ┌─────────────────────────────────────────────────────┐ │
│  │ Ask a question about your documents...              │ │
│  └─────────────────────────────────────────────────────┘ │
│  [ Send ]                                                 │
└─────────────────────────────────────────────────────────┘
```

All on dark background (`#0f0f12`), light text, blue/green/purple buttons.
