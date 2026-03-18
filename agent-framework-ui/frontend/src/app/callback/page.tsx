"use client";

import { ScalekitCallback } from "@scalekit-sdk/react";
import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { setBackendToken } from "@/lib/auth-token";

export default function CallbackPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [mounted, setMounted] = useState(false);

  useEffect(() => setMounted(true), []);

  const accessToken = searchParams.get("access_token");
  const returnTo = searchParams.get("returnTo") || "/app";
  const code = searchParams.get("code");
  const state = searchParams.get("state");
  const errorParam = searchParams.get("error");
  const hasBackendToken = !!accessToken;
  const hasAuthParams = !!(code || state || errorParam);

  // Backend OAuth flow: save token and redirect in an effect so redirect completes reliably
  useEffect(() => {
    if (!mounted || !hasBackendToken || !accessToken) return;
    setBackendToken(accessToken);
    router.replace(returnTo);
  }, [mounted, hasBackendToken, accessToken, returnTo, router]);

  // Only run redirect/param logic on the client (avoid "location is not defined" during SSR)
  if (!mounted) {
    return (
      <div style={{ padding: "3rem", textAlign: "center" }}>
        <p>Loading...</p>
      </div>
    );
  }

  // Backend OAuth flow: show message while effect runs redirect
  if (hasBackendToken) {
    return (
      <div style={{ padding: "3rem", textAlign: "center" }}>
        <p>Sign-in successful. Redirecting…</p>
      </div>
    );
  }

  // This page is only hit after Scalekit redirects with ?code=...&state=... (or ?error=...). If opened directly, send to home.
  if (!hasAuthParams) {
    router.replace("/?error=auth_failed&msg=" + encodeURIComponent("Please open the app home page and click Log in to sign in."));
    return (
      <div style={{ padding: "3rem", textAlign: "center" }}>
        <p>Redirecting to home…</p>
      </div>
    );
  }

  return (
    <ScalekitCallback
      onSuccess={() => router.replace("/app")}
      onError={(error: unknown) => {
        let msg = error instanceof Error ? error.message : String(error ?? "unknown");
        const cause = error instanceof Error && (error as Error & { cause?: Error }).cause;
        if (cause instanceof Error && cause.message) msg += " (" + cause.message + ")";
        router.replace("/?error=auth_failed&msg=" + encodeURIComponent(msg));
      }}
      loadingComponent={
        <div style={{ padding: "3rem", textAlign: "center" }}>
          <p>Completing sign in...</p>
        </div>
      }
    />
  );
}
