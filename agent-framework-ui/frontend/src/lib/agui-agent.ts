/**
 * Create an AG-UI HttpAgent pointing at our backend /agui with auth headers.
 */
import { HttpAgent } from "@ag-ui/client";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export function createAgUiAgent(accessToken: string): HttpAgent {
  return new HttpAgent({
    url: `${API_URL}/agui`,
    headers: {
      Authorization: `Bearer ${accessToken}`,
      "Content-Type": "application/json",
      Accept: "text/event-stream",
    },
  });
}
