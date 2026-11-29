
import type { SessionStatus } from "../types";

interface Props {
  status: SessionStatus;
  onStart: () => void;
  onStop: () => void;
}

export function SessionControls({
  status,
  onStart,
  onStop,
}: Props) {
  const active = status === "connected";

  const disabled =
    status === "connecting" ||
    status === "disconnecting";

  return (
    <div className="session-controls">
      <div className={`status status-${status}`}>
        <span className="status-dot" />
        {status === "idle" && "Ready"}
        {status === "connecting" && "Connecting..."}
        {status === "connected" && "Connected"}
        {status === "disconnecting" && "Disconnecting..."}
        {status === "error" && "Connection error"}
      </div>

      <button
        className={active ? "stop-button" : "start-button"}
        disabled={disabled}
        onClick={active ? onStop : onStart}
      >
        {disabled
          ? "Please wait..."
          : active
            ? "End session"
            : "Start session"}
      </button>
    </div>
  );
}
