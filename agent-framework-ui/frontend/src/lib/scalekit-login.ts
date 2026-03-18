/** Options to pass to loginWithRedirect so Scalekit SSO has organization/connection context */
export function getScalekitLoginOptions(returnTo: string) {
  const orgId = process.env.NEXT_PUBLIC_SCALEKIT_ORGANIZATION_ID?.trim() || "";
  const connectionId = process.env.NEXT_PUBLIC_SCALEKIT_CONNECTION_ID?.trim() || "";
  const opts: { returnTo: string; organizationId?: string; connectionId?: string } = { returnTo };
  if (orgId) opts.organizationId = orgId;
  if (connectionId) opts.connectionId = connectionId;
  return opts;
}
