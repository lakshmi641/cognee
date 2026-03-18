/** Token from backend OAuth flow (avoids "No matching state" in browser). */
const BACKEND_AUTH_TOKEN_KEY = "agent_framework_backend_token";

export function getBackendToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(BACKEND_AUTH_TOKEN_KEY);
}

export function setBackendToken(token: string): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(BACKEND_AUTH_TOKEN_KEY, token);
}

export function clearBackendToken(): void {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(BACKEND_AUTH_TOKEN_KEY);
}

export function hasBackendToken(): boolean {
  return !!getBackendToken();
}
