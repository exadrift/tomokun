
/**
 * Tomokun Frontend - API Service Layer
 *
 * This module provides functions for communicating with the backend API.
 * It handles session management, scenario retrieval, and API error handling.
 *
 * API Endpoints:
 *   GET  /api/scenarios        - List all conversation scenarios
 *   POST /api/sessions         - Create a new session
 *   DELETE /api/sessions/{id}  - Terminate a session
 */

import type {
  Scenario,
  CreateSessionResponse,
} from "../types";

const API_BASE = "/api";

/**
 * Retrieve all available conversation scenarios.
 *
 * @returns Promise resolving to an array of Scenario objects
 * @throws Error if the API request fails
 */
export async function getScenarios(): Promise<Scenario[]> {
  const response = await fetch(`${API_BASE}/scenarios`);

  if (!response.ok) {
    throw new Error("Failed to fetch scenarios");
  }

  const data = await response.json();
  return data.scenarios;
}

/**
 * Create a new conversation session.
 *
 * @param scenarioId - The ID of the scenario to use for this session
 * @returns Promise resolving to session details including offer URL
 * @throws Error if the API request fails
 */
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

/**
 * Terminate a conversation session.
 *
 * @param sessionId - The unique session identifier
 * @returns Promise resolving when the session is terminated
 * @throws Error if the API request fails (except 404 which is silently ignored)
 */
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
