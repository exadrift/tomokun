
export interface Scenario {
  id: string;
  name: string;
  description: string;
}

export interface AudioDevice {
  deviceId: string;
  label: string;
}

export type SessionStatus =
  | "idle"
  | "connecting"
  | "connected"
  | "disconnecting"
  | "error";

export interface CreateSessionResponse {
  session_id: string;
  status: string;
  offer_url: string;
}
