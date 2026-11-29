
import type {
  Scenario,
  CreateSessionResponse,
} from "../types";

const API_BASE = "/api";

export async function getScenarios(): Promise<Scenario[]> {
  const response = await fetch(`${API_BASE}/scenarios`);

  if (!response.ok) {
    throw new Error("Failed to fetch scenarios");
  }

  const data = await response.json();
  return data.scenarios;
}

export async function createSession(
  scenarioId: string,
): Promise<CreateSessionResponse> {
  const response = await fetch(`${API_BASE}/sessions`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      scenario_id: scenarioId,
      audio: {
        sample_rate: 16000,
      },
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Failed to create session");
  }

  return response.json();
}

export async function deleteSession(
  sessionId: string,
): Promise<void> {
  const response = await fetch(
    `${API_BASE}/sessions/${sessionId}`,
    { method: "DELETE" },
  );

  if (!response.ok && response.status !== 404) {
    throw new Error("Failed to terminate session");
  }
}
