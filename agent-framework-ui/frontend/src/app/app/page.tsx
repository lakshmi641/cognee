"use client";

import { useScalekitAuth } from "@scalekit-sdk/react";
import { useEffect, useState, useMemo } from "react";
import { createAgUiAgent } from "@/lib/agui-agent";
import { getBackendToken, hasBackendToken, clearBackendToken } from "@/lib/auth-token";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

/** Treat content as tool-call JSON so we don't show it to the user (e.g. Ollama emitting tool call as text). */
function isToolCallLikeContent(content: string): boolean {
  const t = content.trim();
  if (!t.startsWith("{") || !t.endsWith("}")) return false;
  try {
    const o = JSON.parse(t);
    if (typeof o !== "object" || o === null) return false;
    const keys = Object.keys(o);
    return keys.some((k) => k === "_search" || k === "name") && keys.length <= 5;
  } catch {
    return false;
  }
}

async function api(
  path: string,
  opts: { method?: string; body?: unknown; token: string | null }
) {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (opts.token) headers["Authorization"] = `Bearer ${opts.token}`;
  const res = await fetch(`${API_URL}${path}`, {
    method: opts.method || "GET",
    headers,
    body: opts.body ? JSON.stringify(opts.body) : undefined,
  });
  const text = await res.text();
  if (!res.ok) {
    if (res.status === 401) {
      clearBackendToken();
      window.location.href = `${API_URL}/auth/login?returnTo=${encodeURIComponent("/app")}`;
      throw new Error("Token expired. Redirecting to sign in…");
    }
    throw new Error(text || res.statusText);
  }
  return text ? JSON.parse(text) : {};
}

type ChatMessage = { id: string; role: "user" | "assistant"; content: string };

export default function AppPage() {
  const { isAuthenticated: scalekitAuthenticated, isLoading, getAccessToken, logout: scalekitLogout } = useScalekitAuth();
  const isAuthenticated = scalekitAuthenticated || hasBackendToken();
  const [token, setToken] = useState<string | null>(null);
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [uploadText, setUploadText] = useState("");
  const [uploadStatus, setUploadStatus] = useState("");
  const [cognifyStatus, setCognifyStatus] = useState("");
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const aguiAgent = useMemo(() => (token ? createAgUiAgent(token) : null), [token]);

  useEffect(() => {
    if (!isAuthenticated) return;
    const t = getBackendToken();
    if (t) {
      setToken(t);
      return;
    }
    getAccessToken().then(setToken).catch(() => setToken(null));
  }, [isAuthenticated, getAccessToken]);

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      window.location.href = `${API_URL}/auth/login?returnTo=${encodeURIComponent("/app")}`;
    }
  }, [isLoading, isAuthenticated]);

  const handleLogout = () => {
    if (hasBackendToken()) {
      clearBackendToken();
      window.location.href = "/";
    } else {
      scalekitLogout();
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token) return;
    setUploadStatus("Uploading...");
    try {
      const form = new FormData();
      if (uploadFile) form.append("file", uploadFile);
      if (uploadText.trim()) form.append("text", uploadText.trim());
      const res = await fetch(`${API_URL}/api/upload`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
        body: form,
      });
      const resText = await res.text();
      if (!res.ok) {
        if (res.status === 401) {
          clearBackendToken();
          window.location.href = `${API_URL}/auth/login?returnTo=${encodeURIComponent("/app")}`;
          return;
        }
        throw new Error(resText || res.statusText);
      }
      const data = resText ? JSON.parse(resText) : {};
      setUploadStatus(`Uploaded to dataset: ${data.dataset}`);
      setUploadFile(null);
      setUploadText("");
    } catch (err) {
      const msg = (err as Error).message;
      const isNetwork = msg === "Failed to fetch" || msg.includes("NetworkError") || msg.includes("Load failed");
      setUploadStatus(
        isNetwork
          ? "Could not reach the API. Start the backend (in agent-framework-ui/backend): uvicorn app.main:app --reload --port 8000. If it's already running, the request may have timed out—check the backend terminal for errors."
          : `Error: ${msg}`
      );
    }
  };

  const handleCognify = async () => {
    if (!token) return;
    setCognifyStatus("Processing...");
    try {
      await api("/api/cognify", { method: "POST", body: {}, token });
      setCognifyStatus("Done. Knowledge graph updated.");
    } catch (err) {
      const msg = (err as Error).message;
      const isNetwork = msg === "Failed to fetch" || msg.includes("NetworkError") || msg.includes("Load failed");
      setCognifyStatus(
        isNetwork
          ? "Could not reach the API. Start the backend (in agent-framework-ui/backend): uvicorn app.main:app --reload --port 8000. If it's already running, Run cognify may have timed out or the backend may have crashed—check the backend terminal for errors (e.g. 'Text too long for embedding model')."
          : `Error: ${msg}`
      );
    }
  };

  const handleChat = async (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = chatInput.trim();
    if (!trimmed) return;
    if (!aguiAgent) {
      setChatMessages((prev) => [
        ...prev,
        { id: `msg-${Date.now()}-w`, role: "assistant", content: "Chat is still loading. Please wait a moment and try again." },
      ]);
      return;
    }
    const userContent = trimmed;
    setChatInput("");
    const userMsg: ChatMessage = {
      id: `msg-${Date.now()}`,
      role: "user",
      content: userContent,
    };
    setChatMessages((prev) => [...prev, userMsg]);
    setChatLoading(true);
    const runErrorRef = { message: "" };
    try {
      const result = await aguiAgent.runAgent(
        {
          messages: [...chatMessages, userMsg].map((m) => ({
            id: m.id,
            role: m.role,
            content: m.content,
          })),
          threadId: `thread-${token?.slice(-8) || "default"}`,
        },
        {
          onRunErrorEvent: ({ event }: { event: { message?: string } }) => {
            runErrorRef.message = event?.message || "Agent run failed.";
          },
        }
      );
      const newMessages = (result as { newMessages?: Array<{ id?: string; role: string; content?: string }> }).newMessages ?? [];
      const rawContents = newMessages
        .filter((m) => m.role === "assistant" && m.content)
        .map((m) => m.content!);
      // Hide raw tool-call JSON that some models (e.g. Ollama) emit as content
      const assistantContent = rawContents
        .filter((c) => !isToolCallLikeContent(c))
        .join("\n")
        .trim();
      if (assistantContent) {
        setChatMessages((prev) => [
          ...prev,
          { id: `msg-${Date.now()}-a`, role: "assistant", content: assistantContent },
        ]);
      } else if (rawContents.length > 0 && rawContents.every(isToolCallLikeContent)) {
        setChatMessages((prev) => [
          ...prev,
          { id: `msg-${Date.now()}-a`, role: "assistant", content: "The agent searched your documents but didn’t return a text answer. Try asking again or rephrasing your question." },
        ]);
      } else if (runErrorRef.message) {
        setChatMessages((prev) => [
          ...prev,
          { id: `msg-${Date.now()}-a`, role: "assistant", content: `Agent error: ${runErrorRef.message}` },
        ]);
      } else {
        const apiBase = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
        setChatMessages((prev) => [
          ...prev,
          {
            id: `msg-${Date.now()}-a`,
            role: "assistant",
            content: `No response from agent. Check backend logs. Ensure the LLM is reachable: if using direct Ollama, run Ollama locally (ollama run llama3.2) or set LLM_ENDPOINT in backend/.env to your Ollama URL and restart the backend. If using LiteLLM proxy, open ${apiBase}/agui/models to see valid model ids and set LITELLM_MODEL in backend/.env, then restart.`,
          },
        ]);
      }
    } catch (err) {
      const errMsg = (err as Error).message;
      const is401 = errMsg.includes("401") || /unauthorized/i.test(errMsg);
      if (is401 && hasBackendToken()) {
        clearBackendToken();
        window.location.href = `${API_URL}/auth/login?returnTo=${encodeURIComponent("/app")}`;
        return;
      }
      setChatMessages((prev) => [
        ...prev,
        { id: `msg-${Date.now()}-e`, role: "assistant", content: `Error: ${errMsg}` },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  if (isLoading || !isAuthenticated) {
    return (
      <div style={{ padding: "2rem", textAlign: "center" }}>
        <p>Loading...</p>
      </div>
    );
  }

  return (
    <div style={{ maxWidth: 720, margin: "0 auto", padding: "2rem" }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "2rem" }}>
        <h1 style={{ margin: 0 }}>Knowledge Agent</h1>
        <div style={{ display: "flex", gap: "0.5rem" }}>
          <a href="/" style={{ color: "#a1a1aa", fontSize: 14 }}>
            Home
          </a>
          <button
            type="button"
            onClick={handleLogout}
            style={{
              padding: "0.4rem 0.8rem",
              background: "transparent",
              color: "#a1a1aa",
              border: "1px solid #3f3f46",
              borderRadius: 6,
              cursor: "pointer",
              fontSize: 14,
            }}
          >
            Log out
          </button>
        </div>
      </header>

      <section style={{ marginBottom: "2rem" }}>
        <h2 style={{ fontSize: 18, marginBottom: "0.75rem" }}>Upload</h2>
        <form onSubmit={handleUpload} style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
          <input
            type="file"
            accept=".txt,.md,.pdf"
            onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
            style={{ padding: "0.5rem", background: "#18181b", border: "1px solid #3f3f46", borderRadius: 6, color: "#e4e4e7" }}
          />
          <textarea
            placeholder="Or paste text here"
            value={uploadText}
            onChange={(e) => setUploadText(e.target.value)}
            rows={3}
            style={{ padding: "0.5rem", background: "#18181b", border: "1px solid #3f3f46", borderRadius: 6, color: "#e4e4e7", resize: "vertical" }}
          />
          <button
            type="submit"
            style={{
              padding: "0.6rem 1rem",
              background: "#3b82f6",
              color: "#fff",
              border: "none",
              borderRadius: 6,
              cursor: "pointer",
              alignSelf: "flex-start",
            }}
          >
            Upload
          </button>
        </form>
        {uploadStatus && <p style={{ marginTop: "0.5rem", fontSize: 14, color: "#a1a1aa" }}>{uploadStatus}</p>}
      </section>

      <section style={{ marginBottom: "2rem" }}>
        <h2 style={{ fontSize: 18, marginBottom: "0.75rem" }}>Process</h2>
        <p style={{ fontSize: 14, color: "#a1a1aa", marginBottom: "0.5rem" }}>
          Build the knowledge graph (Neo4j) and vectors from your uploaded documents.
        </p>
        <button
          type="button"
          onClick={handleCognify}
          style={{
            padding: "0.6rem 1rem",
            background: "#22c55e",
            color: "#fff",
            border: "none",
            borderRadius: 6,
            cursor: "pointer",
          }}
        >
          Run cognify
        </button>
        {cognifyStatus && <p style={{ marginTop: "0.5rem", fontSize: 14, color: "#a1a1aa" }}>{cognifyStatus}</p>}
      </section>

      <section>
        <h2 style={{ fontSize: 18, marginBottom: "0.75rem" }}>Chat (AG-UI)</h2>
        <p style={{ fontSize: 14, color: "#a1a1aa", marginBottom: "0.75rem" }}>
          Streams via AG-UI protocol from the knowledge agent.
        </p>
        {!aguiAgent && (
          <p style={{ fontSize: 14, color: "#a1a1aa", marginBottom: "0.75rem" }}>Preparing chat…</p>
        )}
        <div style={{ marginBottom: "1rem", maxHeight: 320, overflowY: "auto", padding: "0.75rem", background: "#18181b", borderRadius: 8, border: "1px solid #3f3f46" }}>
          {chatMessages.length === 0 && (
            <p style={{ margin: 0, color: "#71717a", fontSize: 14 }}>Ask a question about your documents…</p>
          )}
          {chatMessages.map((m) => (
            <div
              key={m.id}
              style={{
                marginBottom: "0.75rem",
                padding: "0.5rem 0.75rem",
                borderRadius: 8,
                background: m.role === "user" ? "#3f3f46" : "transparent",
                textAlign: m.role === "user" ? "right" : "left",
              }}
            >
              <span style={{ fontSize: 12, color: "#a1a1aa", marginRight: "0.5rem" }}>{m.role}</span>
              <span style={{ whiteSpace: "pre-wrap" }}>{m.content}</span>
            </div>
          ))}
        </div>
        <form onSubmit={handleChat} style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
          <textarea
            placeholder={aguiAgent ? "Ask a question about your documents..." : "Preparing chat…"}
            value={chatInput}
            onChange={(e) => setChatInput(e.target.value)}
            rows={2}
            disabled={chatLoading}
            style={{ padding: "0.5rem", background: "#18181b", border: "1px solid #3f3f46", borderRadius: 6, color: "#e4e4e7", resize: "vertical" }}
          />
          <button
            type="submit"
            disabled={chatLoading || !chatInput.trim()}
            style={{
              padding: "0.6rem 1rem",
              background: chatLoading || !chatInput.trim() ? "#4c4c55" : "#8b5cf6",
              color: "#fff",
              border: "none",
              borderRadius: 6,
              cursor: chatLoading || !chatInput.trim() ? "not-allowed" : "pointer",
              alignSelf: "flex-start",
            }}
          >
            {chatLoading ? "Thinking…" : "Send"}
          </button>
        </form>
      </section>
    </div>
  );
}
