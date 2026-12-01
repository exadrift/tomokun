
/**
 * Tomokun Frontend - Audio Devices Hook
 *
 * A custom hook for managing audio device enumeration and selection.
 * Handles device listing, permission requests, and device change events.
 *
 * Features:
 * - Enumerates available audio input/output devices
 * - Requests microphone permission when needed
 * - Handles device change events dynamically
 * - Provides error handling for device access failures
 *
 * @returns Object containing device lists, current selections, and control methods
 *
 * @example
 * ```tsx
 * const audio = useAudioDevices();
 *
 * // Access devices
 * console.log(audio.microphones);
 * console.log(audio.speakers);
 *
 * // Select devices
 * audio.setMicrophoneId(deviceId);
 * audio.setSpeakerId(deviceId);
 * ```
 */

import { useCallback, useEffect, useState } from "react";
import type { AudioDevice } from "../types";

export function useAudioDevices() {
  const [microphones, setMicrophones] = useState<AudioDevice[]>([]);
  const [speakers, setSpeakers] = useState<AudioDevice[]>([]);

  const [microphoneId, setMicrophoneId] = useState("");
  const [speakerId, setSpeakerId] = useState("");

  const [permissionGranted, setPermissionGranted] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  /**
   * Refresh the list of available audio devices.
   *
   * This method queries the browser's MediaDevice API to get the latest
   * list of microphones and speakers.
   */
  const refreshDevices = useCallback(async () => {
    if (!navigator.mediaDevices?.enumerateDevices) {
      throw new Error("Audio device enumeration is not supported.");
    }

    const devices = await navigator.mediaDevices.enumerateDevices();

    const inputs = devices
      .filter((d) => d.kind === "audioinput")
      .map((d, index) => ({
        deviceId: d.deviceId,
        label: d.label || `Microphone ${index + 1}`,
      }));

    const outputs = devices
      .filter((d) => d.kind === "audiooutput")
      .map((d, index) => ({
        deviceId: d.deviceId,
        label: d.label || `Speaker ${index + 1}`,
      }));

    setMicrophones(inputs);
    setSpeakers(outputs);

    setMicrophoneId((current) =>
      inputs.some((d) => d.deviceId === current)
        ? current
        : inputs[0]?.deviceId ?? "",
    );

    setSpeakerId((current) =>
      outputs.some((d) => d.deviceId === current)
        ? current
        : outputs[0]?.deviceId ?? "",
    );
  }, []);

  const requestPermissions = useCallback(async () => {
    if (!navigator.mediaDevices?.getUserMedia) {
      throw new Error("Microphone access requires a secure browser context.");
    }

    const stream = await navigator.mediaDevices.getUserMedia({
      audio: true,
    });

    stream.getTracks().forEach((track) => track.stop());

    setPermissionGranted(true);
    await refreshDevices();
  }, [refreshDevices]);

  useEffect(() => {
    let cancelled = false;

    async function initialize() {
      setLoading(true);

      try {
        // Enumerate first, so devices available without permission
        // can be discovered immediately.
        await refreshDevices();

        // Request permission automatically if labels are not available.
        const devices = await navigator.mediaDevices.enumerateDevices();
        const hasLabels = devices.some(
          (d) => d.kind === "audioinput" && d.label,
        );

        if (!hasLabels) {
          await requestPermissions();
        } else {
          setPermissionGranted(true);
          await refreshDevices();
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to initialize audio devices.",
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    initialize();

    const handleDeviceChange = () => {
      refreshDevices().catch(console.error);
    };

    navigator.mediaDevices?.addEventListener(
      "devicechange",
      handleDeviceChange,
    );

    return () => {
      cancelled = true;

      navigator.mediaDevices?.removeEventListener(
        "devicechange",
        handleDeviceChange,
      );
    };
  }, [refreshDevices, requestPermissions]);

  return {
    microphones,
    speakers,
    microphoneId,
    speakerId,
    setMicrophoneId,
    setSpeakerId,
    refreshDevices,
    permissionGranted,
    loading,
    error,
  };
}
