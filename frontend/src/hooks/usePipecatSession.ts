/**
 * Tomokun Frontend - Pipecat Session Hook
 *
 * This custom hook manages the complete session lifecycle using the Pipecat
 * client library. It handles session creation, WebRTC connection, and cleanup.
 *
 * Features:
 * - Session creation via backend API
 * - WebRTC connection management with SmallWebRTC transport
 * - Device selection (microphone and speaker)
 * - Error handling and recovery
 *
 * @example
 * ```tsx
 * const session = usePipecatSession();
 *
 * // Start a conversation
 * await session.startSession({
 *   scenarioId: 'english-tutor',
 *   microphoneId: 'default',
 *   speakerId: 'default'
 * });
 *
 * // Stop the conversation
 * await session.stopSession();
 * ```
 */

import { useCallback, useRef, useState } from "react";

import { PipecatClient } from "@pipecat-ai/client-js";
import { SmallWebRTCTransport } from "@pipecat-ai/small-webrtc-transport";

import type { SessionStatus } from "../types";

import {
  createSession,
  deleteSession,
} from "../services/api";

interface SessionOptions {
  scenarioId: string;
  microphoneId: string;
  speakerId: string;
}

export function usePipecatSession() {
  const clientRef = useRef<PipecatClient | null>(null);
  const sessionIdRef = useRef<string | null>(null);
  const startingRef = useRef(false);

  const [client, setClient] = useState<PipecatClient | null>(null);
  const [status, setStatus] = useState<SessionStatus>("idle");
  const [error, setError] = useState<string | null>(null);

  /**
   * Start a new conversation session.
   *
   * This method:
   * 1. Creates a session on the backend
   * 2. Sets up WebRTC transport
   * 3. Initializes the Pipecat client
   * 4. Connects to the session
   * 5. Configures audio devices
   *
   * @param options - Session configuration
   * @param options.scenarioId - The conversation scenario to use
   * @param options.microphoneId - The microphone device ID
   * @param options.speakerId - The speaker device ID
   *
   * @throws Error if session creation or connection fails
   */
  const startSession = useCallback(
    async ({
      scenarioId,
      microphoneId,
      speakerId,
    }: SessionOptions) => {
      if (startingRef.current || clientRef.current) {
        return;
      }

      startingRef.current = true;
      setStatus("connecting");
      setError(null);

      let sessionId: string | null = null;
      let pcClient: PipecatClient | null = null;

      try {
        // 1. Create the backend session.
        const session = await createSession(scenarioId);
        sessionId = session.session_id;
        sessionIdRef.current = sessionId;

        const endpoint = new URL(
          session.offer_url,
          window.location.origin,
        ).toString();

        // 2. Create the Pipecat transport.
        const transport = new SmallWebRTCTransport({
          webrtcRequestParams: {
            endpoint,
          },
        });

        // 3. Create the client.
        pcClient = new PipecatClient({
          transport,
          enableMic: false,
          enableCam: false,
          callbacks: {
            onConnected: () => {
              console.log("Pipecat connected");
              setStatus("connected");
            },

            onDisconnected: () => {
              console.log("Pipecat disconnected");
              setStatus("idle");
            },

            onTransportStateChanged: (state) => {
              console.log("Transport state:", state);
            },

            onError: (message) => {
              console.error("Pipecat client error:", message);
              setError("An audio connection error occurred.");
            },

            onDeviceError: (device, error) => {
              console.error("Audio device error:", device, error);
              setError("Unable to access the selected audio device.");
            },
          },
        });

        clientRef.current = pcClient;
        setClient(pcClient);

        console.log("Pipecat signaling configuration:", {
          endpoint,
          transport,
        });

        // 4. Connect to our session-specific backend endpoint.
        await pcClient.connect();

        // 5. Select the requested devices.
        if (microphoneId) {
          await pcClient.updateMic(microphoneId);
        }

        if (speakerId) {
          await pcClient.updateSpeaker(speakerId);
        }

        // 6. Start sending microphone audio.
        await pcClient.enableMic(true);

        console.log("Audio session ready");

      } catch (err) {
        console.error("Failed to start session:", err);

        setError(
          err instanceof Error
            ? err.message
            : "Unable to start audio session.",
        );

        if (pcClient) {
          await pcClient.disconnect().catch(console.error);
        }

        clientRef.current = null;
        sessionIdRef.current = null;
        setClient(null);

        if (sessionId) {
          await deleteSession(sessionId).catch(console.error);
        }

        setStatus("error");

      } finally {
        startingRef.current = false;
      }
    },
    [],
  );

  /**
   * Stop and clean up the current session.
   *
   * This method:
   * 1. Disconnects the Pipecat client
   * 2. Deletes the session on the backend
   * 3. Resets internal state
   *
   * @throws Error if disconnection fails (logged but not thrown)
   */
  const stopSession = useCallback(async () => {
    const pcClient = clientRef.current;
    const sessionId = sessionIdRef.current;

    if (!pcClient && !sessionId) {
      setStatus("idle");
      return;
    }

    setStatus("disconnecting");

    // Clear references immediately to prevent duplicate cleanup.
    clientRef.current = null;
    sessionIdRef.current = null;

    try {
      if (pcClient) {
        await pcClient.disconnect();
      }
    } catch (err) {
      console.error("Error disconnecting Pipecat:", err);
    } finally {
      if (sessionId) {
        await deleteSession(sessionId).catch(console.error);
      }

      setClient(null);
      setStatus("idle");
    }
  }, []);

  return {
    client,
    status,
    error,
    startSession,
    stopSession,
  };
}
