
/**
 * Tomokun Frontend - Audio Device Selector Component
 *
 * A component for selecting microphone and speaker devices.
 * Uses the browser's MediaDevice API to enumerate available devices.
 *
 * @example
 * ```tsx
 * <AudioDeviceSelector
 *   microphones={microphones}
 *   speakers={speakers}
 *   microphoneId={selectedMicId}
 *   speakerId={selectedSpeakerId}
 *   onMicrophoneChange={handleMicChange}
 *   onSpeakerChange={handleSpeakerChange}
 * />
 * ```
 */

import type { AudioDevice } from "../types";

interface Props {
  microphones: AudioDevice[];
  speakers: AudioDevice[];
  microphoneId: string;
  speakerId: string;
  onMicrophoneChange: (id: string) => void;
  onSpeakerChange: (id: string) => void;
}

export function AudioDeviceSelector({
  microphones,
  speakers,
  microphoneId,
  speakerId,
  onMicrophoneChange,
  onSpeakerChange,
}: Props) {
  return (
    <>
      <div className="field">
        <label htmlFor="microphone">Microphone</label>

        <select
          id="microphone"
          value={microphoneId}
          onChange={(e) => onMicrophoneChange(e.target.value)}
        >
          {microphones.length === 0 && (
            <option value="">No microphones detected</option>
          )}

          {microphones.map((device) => (
            <option key={device.deviceId} value={device.deviceId}>
              {device.label}
            </option>
          ))}
        </select>
      </div>

      <div className="field">
        <label htmlFor="speaker">Speaker</label>

        <select
          id="speaker"
          value={speakerId}
          onChange={(e) => onSpeakerChange(e.target.value)}
        >
          {speakers.map((device) => (
            <option key={device.deviceId} value={device.deviceId}>
              {device.label}
            </option>
          ))}
        </select>
      </div>
    </>
  );
}
