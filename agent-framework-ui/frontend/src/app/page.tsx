"use client";

import { useScalekitAuth } from "@scalekit-sdk/react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { hasBackendToken, clearBackendToken } from "@/lib/auth-token";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function HomePage() {
  const searchParams = useSearchParams();
  const authError = searchParams.get("error") === "auth_failed";
  const authErrorMsg = searchParams.get("msg") || "";
  const { isLoading, isAuthenticated: scalekitAuthenticated, user, logout: scalekitLogout } = useScalekitAuth();
  const [mounted, setMounted] = useState(false);

  useEffect(() => setMounted(true), []);

  // Only use localStorage-dependent auth after mount to avoid hydration mismatch
  const isAuthenticated = mounted && (scalekitAuthenticated || hasBackendToken());

  const handleLogin = () => {
    window.location.href = `${API_URL}/auth/login?returnTo=${encodeURIComponent("/app")}`;
  };

  const handleLogout = () => {
    if (hasBackendToken()) {
      clearBackendToken();
      window.location.href = "/";
    } else {
      scalekitLogout();
    }
  };

  if (!mounted) {
    return (
      <div style={{ padding: "2rem", textAlign: "center" }}>
        <p>Loading...</p>
      </div>
    );
  }

  if (isLoading && !hasBackendToken()) {
    return (
      <div style={{ padding: "2rem", textAlign: "center" }}>
        <p>Loading...</p>
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <div style={{ padding: "2rem", maxWidth: 480, margin: "0 auto" }}>
        <h1 style={{ marginBottom: "1rem" }}>Agent Framework</h1>
        {authError && (
          <div style={{ marginBottom: "1.5rem", padding: "1rem", background: "#fef2f2", border: "1px solid #fecaca", borderRadius: 8 }}>
            <p style={{ margin: 0, color: "#b91c1c", fontWeight: 600 }}>Sign-in failed</p>
            {authErrorMsg && <p style={{ margin: "0.5rem 0 0", color: "#991b1b", fontSize: 14 }}>{decodeURIComponent(authErrorMsg)}</p>}
            <p style={{ margin: "0.75rem 0 0", color: "#7f1d1d", fontSize: 13 }}>
              {authErrorMsg?.includes("organization_id") || authErrorMsg?.includes("connection_id") || authErrorMsg?.includes("additional details") ? (
                <>Get your <strong>Organization ID</strong> from Scalekit dashboard → <strong>Organizations</strong> → your org → copy ID. In <code>frontend/.env.local</code> set <code>NEXT_PUBLIC_SCALEKIT_ORGANIZATION_ID=org_xxxxx</code>, then restart and try again.</>
              ) : authErrorMsg?.includes("Please open") || authErrorMsg?.includes("No authentication parameters") ? (
                <>Use the button below to sign in. Do not open <code>/callback</code> in the address bar.</>
              ) : authErrorMsg?.includes("No matching state found in storage") ? (
                <>The state stored when you left was not found when you returned—usually because the callback opened in a <strong>different tab</strong> or storage was cleared. Use <strong>one tab only</strong>: click <strong>Log in</strong> below, sign in at Scalekit, and let the browser redirect back in the same tab. Try in Chrome Incognito if it keeps happening. See <code>WHY-NO-MATCHING-STATE.md</code> in the project.</>
              ) : authErrorMsg?.includes("Failed to process authentication callback") ? (
                <>Complete login in the <strong>same browser tab</strong> (do not open the callback link in a new tab). Ensure <strong>Allowed callback URLs</strong> includes exactly <code>http://localhost:3001/callback</code>. In Scalekit dashboard check <strong>Auth Logs</strong> for the failure reason. Then try <strong>Log in</strong> again.</>
              ) : (
                <>In Scalekit dashboard go to <strong>Applications</strong> → your client → add <strong>Redirect URI</strong>: <code>http://localhost:3001/callback</code>. Then try again.</>
              )}
            </p>
            {(authErrorMsg?.includes("Please open") || authErrorMsg?.includes("No authentication parameters")) && (
              <button
                type="button"
                onClick={handleLogin}
                style={{ marginTop: "0.75rem", padding: "0.5rem 1rem", background: "#dc2626", color: "#fff", border: "none", borderRadius: 6, cursor: "pointer", fontWeight: 600 }}
              >
                Log in now →
              </button>
            )}
          </div>
        )}
        <p style={{ marginBottom: "1.5rem", color: "#a1a1aa" }}>
          Upload documents and chat with an AI agent over your knowledge. Sign in to continue.
        </p>
        <button
          type="button"
          onClick={handleLogin}
          style={{
            padding: "0.6rem 1.2rem",
            background: "#3b82f6",
            color: "#fff",
            border: "none",
            borderRadius: 6,
            cursor: "pointer",
            fontSize: 16,
          }}
        >
          Log in
        </button>
      </div>
    );
  }

  return (
    <div style={{ padding: "2rem", maxWidth: 600, margin: "0 auto" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1.5rem" }}>
        <h1 style={{ margin: 0 }}>Agent Framework</h1>
        <div style={{ display: "flex", alignItems: "center", gap: "1rem" }}>
          <span style={{ color: "#a1a1aa", fontSize: 14 }}>
            {user?.profile?.name || user?.profile?.email || "User"}
          </span>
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
      </div>
      <p style={{ color: "#a1a1aa", marginBottom: "1.5rem" }}>
        Upload documents, process them into a knowledge graph (Neo4j), and chat with the agent.
      </p>
      <Link
        href="/app"
        style={{
          display: "inline-block",
          padding: "0.6rem 1.2rem",
          background: "#3b82f6",
          color: "#fff",
          borderRadius: 6,
          textDecoration: "none",
          fontWeight: 500,
        }}
      >
        Open app →
      </Link>
    </div>
  );
}
