"use client";

import { ScalekitAuthProvider } from "@scalekit-sdk/react";
import "./globals.css";

const envUrl = (process.env.NEXT_PUBLIC_SCALEKIT_ENVIRONMENT_URL || "").trim();
const clientId = (process.env.NEXT_PUBLIC_SCALEKIT_CLIENT_ID || "").trim();
const hasValidEnv = envUrl.length > 0 && !envUrl.includes("YOUR_ENVIRONMENT") && envUrl.startsWith("https://");
const redirectUri = process.env.NEXT_PUBLIC_SCALEKIT_REDIRECT_URI?.trim() || "";
const postLogoutUri = process.env.NEXT_PUBLIC_SCALEKIT_POST_LOGOUT_REDIRECT_URI?.trim() || "";

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  if (clientId && !hasValidEnv) {
    return (
      <html lang="en">
        <body style={{ fontFamily: "system-ui", padding: "2rem", maxWidth: 560 }}>
          <h1 style={{ color: "#dc2626" }}>Scalekit not configured</h1>
          <p>
            <strong>“Invalid domain in request”</strong> happens when the Scalekit Environment URL is missing or still a placeholder.
          </p>
          <ol style={{ lineHeight: 1.8 }}>
            <li>Open <strong>https://app.scalekit.com</strong> → <strong>Settings</strong> → <strong>Environments</strong> (or <strong>Developers</strong> / <strong>API</strong>).</li>
            <li>Copy the <strong>Environment URL</strong> (e.g. <code>https://xxxxx.scalekit.cloud</code>).</li>
            <li>In <code>frontend/.env.local</code> set <code>NEXT_PUBLIC_SCALEKIT_ENVIRONMENT_URL</code> to that URL.</li>
            <li>In Scalekit go to <strong>Applications</strong> → Default Client → add <strong>Redirect URI</strong>: <code>http://localhost:3001/callback</code> (or your app port).</li>
            <li>Restart the frontend (<code>npm run dev</code>).</li>
          </ol>
          <p style={{ marginTop: "1rem", fontSize: 14, color: "#71717a" }}>See <strong>SCALEKIT-WHERE-TO-FIND-ENVIRONMENT-URL.md</strong> in the project for more places to find the URL in the dashboard.</p>
        </body>
      </html>
    );
  }

  return (
    <html lang="en">
      <body>
        {hasValidEnv && clientId ? (
          <ScalekitAuthProvider
            environmentUrl={envUrl}
            clientId={clientId}
            redirectUri={redirectUri || "http://localhost:3001/callback"}
            postLogoutRedirectUri={postLogoutUri || "http://localhost:3001"}
            storage="localStorage"
            onRedirectCallback={({ appState }) => {
              if (typeof window !== "undefined") {
                window.history.replaceState({}, "", appState?.returnTo || "/");
              }
            }}
          >
            {children}
          </ScalekitAuthProvider>
        ) : (
          children
        )}
      </body>
    </html>
  );
}
