/**
 * Tomokun Frontend - TypeScript Type Definitions
 *
 * This module exports shared TypeScript types used across the application.
 * These types ensure type safety between frontend components and the backend API.
 */

export interface Scenario {
  /**
   * Unique identifier for the conversation scenario.
   * Used when creating sessions.
   */
  id: string;
  /**
   * Human-readable name for the scenario.
   */
  name: string;
  /**
   * Brief description of the scenario's purpose.
   */
  description: string;
}

export interface AudioDevice {
  /**
   * The unique device identifier from the browser's MediaDevice API.
   */
  deviceId: string;
  /**
   * The human-readable label for the device (may be empty before permissions granted).
   */
  label: string;
}

/**
 * Current state of a conversation session.
 */
export type SessionStatus =
  | "idle"          // No session active
  | "connecting"    // Establishing WebRTC connection
  | "connected"     // Active conversation
  | "disconnecting" // Terminating session
  | "error"         // Error state
  ;

export interface CreateSessionResponse {
  /**
   * The unique session identifier assigned by the backend.
   */
  session_id: string;
  /**
   * The current status of the session.
   */
  status: string;
  /**
   * The endpoint URL for WebRTC offer/answer negotiation.
   */
  offer_url: string;
}
