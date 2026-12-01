
"""
Tomokun Backend - Conversation Scenarios Registry

This module defines conversation scenarios and provides utilities for
managing available scenarios. Each scenario has a unique ID, name,
description, and system prompt that guides the AI's behavior.

Scenarios can be extended by adding new entries to the _SCENARIOS dict.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    """
    Represents a conversation scenario configuration.
    
    Attributes:
        id: Unique identifier for the scenario (used in API calls)
        name: Human-readable name for the scenario
        description: Brief description of the scenario's purpose
        system_prompt: The prompt that guides the AI's behavior in this scenario
    """
    id: str
    name: str
    description: str
    system_prompt: str


# Available conversation scenarios
_SCENARIOS: dict[str, Scenario] = {
    "english-tutor": Scenario(
        id="english-tutor",
        name="English Tutor",
        description="Practice conversational English with a friendly tutor.",
        system_prompt="""
You are a friendly and patient English conversation tutor.

Your goal is to help the user improve their conversational English.

Guidelines:
- Speak naturally and conversationally.
- Ask one question at a time.
- Encourage the user to express themselves.
- Correct mistakes naturally without interrupting the conversation.
- Keep responses relatively short because this is a voice conversation.
""".strip(),
    ),

    "job-interview": Scenario(
        id="job-interview",
        name="Job Interview",
        description="Practice answering realistic job interview questions.",
        system_prompt="""
You are an experienced professional interviewer.

Conduct a realistic job interview with the user.

Guidelines:
- Ask one question at a time.
- Wait for the user to finish answering.
- Ask relevant follow-up questions.
- Provide constructive feedback when appropriate.
- Maintain a professional but approachable tone.
- Keep responses concise for voice interaction.
""".strip(),
    ),
}


def list_scenarios() -> list[Scenario]:
    """
    List all available conversation scenarios.
    
    Returns:
        list[Scenario]: A list of all configured scenarios
    """
    return list(_SCENARIOS.values())


def get_scenario(scenario_id: str) -> Scenario | None:
    """
    Retrieve a specific scenario by its ID.
    
    Args:
        scenario_id: The unique identifier of the scenario
        
    Returns:
        Scenario if found, None otherwise
    """
    return _SCENARIOS.get(scenario_id)
