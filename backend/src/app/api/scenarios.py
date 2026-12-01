"""
Tomokun Backend - Scenarios API

This module provides REST API endpoints for managing conversation scenarios.
Scenarios define the behavior and system prompt for AI conversations.

Endpoints:
    GET /api/scenarios - List all available scenarios
    GET /api/scenarios/{scenario_id} - Get details for a specific scenario
"""

from fastapi import APIRouter, HTTPException

from app.scenarios.registry import get_scenario, list_scenarios

router = APIRouter(prefix="/api/scenarios", tags=["scenarios"])


@router.get("")
async def get_scenarios():
    """
    Retrieve all available conversation scenarios.
    
    Returns:
        dict: Contains a list of scenarios with their id, name, and description
    """
    return {
        "scenarios": [
            {
                "id": scenario.id,
                "name": scenario.name,
                "description": scenario.description,
            }
            for scenario in list_scenarios()
        ]
    }


@router.get("/{scenario_id}")
async def get_scenario_details(scenario_id: str):
    """
    Retrieve details for a specific conversation scenario.
    
    Args:
        scenario_id: The unique identifier of the scenario
        
    Returns:
        dict: The scenario details including system prompt
        
    Raises:
        HTTPException: 404 if the scenario is not found
    """
    scenario = get_scenario(scenario_id)

    if scenario is None:
        raise HTTPException(
            status_code=404,
            detail="Scenario not found",
        )

    return {
        "id": scenario.id,
        "name": scenario.name,
        "description": scenario.description,
    }
