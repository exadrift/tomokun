
from fastapi import APIRouter, HTTPException

from app.scenarios.registry import get_scenario, list_scenarios

router = APIRouter(prefix="/api/scenarios", tags=["scenarios"])


@router.get("")
async def get_scenarios():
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
