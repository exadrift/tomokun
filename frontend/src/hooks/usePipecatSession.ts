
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
