
/**
 * Tomokun Frontend - Scenario Selector Component
 *
 * A dropdown component for selecting a conversation scenario.
 * Displays all available scenarios and their descriptions.
 *
 * @example
 * ```tsx
 * <ScenarioSelector
 *   scenarios={scenarios}
 *   value={selectedScenarioId}
 *   onChange={(id) => setSelectedScenarioId(id)}
 * />
 * ```
 */

import type { Scenario } from "../types";

interface Props {
  scenarios: Scenario[];
  value: string;
  onChange: (value: string) => void;
}

export function ScenarioSelector({
  scenarios,
  value,
  onChange,
}: Props) {
  const selected = scenarios.find((s) => s.id === value);

  return (
    <div className="field">
      <label htmlFor="scenario">Conversation scenario</label>

      <select
        id="scenario"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        {scenarios.map((scenario) => (
          <option key={scenario.id} value={scenario.id}>
            {scenario.name}
          </option>
        ))}
      </select>

      {selected && (
        <p className="field-description">
          {selected.description}
        </p>
      )}
    </div>
  );
}
