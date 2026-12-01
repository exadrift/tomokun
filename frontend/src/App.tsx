/**
 * Tomokun Frontend - Main Application Component
 *
 * This component serves as the entry point for the React application.
 * It manages the application state, including scenarios, audio devices,
 * and the Pipecat conversation session.
 *
 * Features:
 * - Scenario selection and loading
 * - Audio device management
 * - Pipecat session integration
 * - Error display for various failure modes
 *
 * @returns The main application UI component
 */

import { useEffect, useState } from "react";

import { getScenarios } from "./services/api";
import { useAudioDevices } from "./hooks/useAudioDevices";
import { usePipecatSession } from "./hooks/usePipecatSession";

import { ScenarioSelector } from "./components/ScenarioSelector";
import { AudioDeviceSelector } from "./components/AudioDeviceSelector";
import { SessionControls } from "./components/SessionControls";

import type { Scenario } from "./types";

import {
  PipecatClientProvider,
} from "@pipecat-ai/client-react";

import { PipecatAudio } from "./components/PipecatAudio";

function App() {
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [scenarioId, setScenarioId] = useState("");
  const [loading, setLoading] = useState(true);
  const [appError, setAppError] = useState<string | null>(null);

  const audio = useAudioDevices();
  const session = usePipecatSession();

  useEffect(() => {
    getScenarios()
      .then((items) => {
        setScenarios(items);
        setScenarioId(items[0]?.id ?? "");
      })
      .catch((error) => {
        setAppError(error.message);
      })
      .finally(() => setLoading(false));
  }, []);

  const handleStart = async () => {
    try {
      await session.startSession({
        scenarioId,
        microphoneId: audio.microphoneId,
        speakerId: audio.speakerId,
      });
    } catch (error) {
      setAppError(
        error instanceof Error ? error.message : "Audio setup failed",
      );
    }
  };

  if (loading) {
    return <main className="app"><p>Loading...</p></main>;
  }

  const appContent = (
    <main className="app">
      <section className="chat-card">
        <header className="header">
          <div className="logo">◉</div>
          <div>
            <h1>Tomokun</h1>
            <p>Realtime AI conversations</p>
          </div>
        </header>

        {appError && (
          <div className="error-message">{appError}</div>
        )}

        <ScenarioSelector
          scenarios={scenarios}
          value={scenarioId}
          onChange={setScenarioId}
        />

        {audio.error && (
          <div className="error-message">
            {audio.error}
          </div>
        )}

        <AudioDeviceSelector
          microphones={audio.microphones}
          speakers={audio.speakers}
          microphoneId={audio.microphoneId}
          speakerId={audio.speakerId}
          onMicrophoneChange={audio.setMicrophoneId}
          onSpeakerChange={audio.setSpeakerId}
        />

        <SessionControls
          status={session.status}
          onStart={handleStart}
          onStop={session.stopSession}
        />

        {session.error && (
          <div className="error-message">{session.error}</div>
        )}
      </section>
    </main>
  );

  if (session.client) {
    return (
      <PipecatClientProvider client={session.client}>
        {appContent}
        <PipecatAudio />
      </PipecatClientProvider>
    );
  }

  return appContent;
}

export default App;
