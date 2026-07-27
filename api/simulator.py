"""
What-If Traffic Scenario Simulator Engine for UrbanPulse ITS.

Simulates hypothetical traffic impacts (road closures, accidents, volume spikes, public events)
and calculates expected speed reduction, congestion impact, and ETA deltas clearly labeled SIMULATION.
"""

import datetime
from typing import Dict, Any
from pydantic import BaseModel, Field


class SimulationRequest(BaseModel):
    """Schema for requesting What-If traffic scenario simulations."""
    scenario_type: str = Field(..., example="ROAD_CLOSURE") # ROAD_CLOSURE, ACCIDENT, VOLUME_SPIKE, PUBLIC_EVENT
    target_corridor: str = Field(..., example="Bandra")
    duration_minutes: int = Field(default=30, ge=5, le=360)
    severity_factor: float = Field(default=1.0, ge=0.1, le=2.0)


class TrafficScenarioSimulator:
    """Calculates scenario impacts on speed, congestion, and nearby affected corridors."""

    @staticmethod
    def run_simulation(req: SimulationRequest) -> Dict[str, Any]:
        """
        Executes a What-If traffic scenario simulation.

        Returns:
            Dict[str, Any]: Simulation impact report clearly tagged as SIMULATION.
        """
        corridor = req.target_corridor
        stype = req.scenario_type.upper()

        if stype == "ROAD_CLOSURE":
            speed_drop_pct = min(85.0, 70.0 * req.severity_factor)
            travel_delay_mins = round(15.0 * req.severity_factor, 1)
            affected_zones = [f"{corridor} Arterial", "Adjacent Corridor A", "Adjacent Corridor B"]
            desc = f"Simulating complete road closure on {corridor} corridor for {req.duration_minutes} minutes."
        elif stype == "ACCIDENT":
            speed_drop_pct = min(75.0, 50.0 * req.severity_factor)
            travel_delay_mins = round(12.0 * req.severity_factor, 1)
            affected_zones = [f"{corridor} Junction", "Feeder Road 1"]
            desc = f"Simulating major 2-lane traffic accident on {corridor} for {req.duration_minutes} minutes."
        elif stype == "VOLUME_SPIKE":
            speed_drop_pct = min(50.0, 35.0 * req.severity_factor)
            travel_delay_mins = round(8.0 * req.severity_factor, 1)
            affected_zones = [f"{corridor} Commuting Corridor"]
            desc = f"Simulating +35% sudden traffic volume surge on {corridor}."
        else: # PUBLIC_EVENT
            speed_drop_pct = min(60.0, 40.0 * req.severity_factor)
            travel_delay_mins = round(10.0 * req.severity_factor, 1)
            affected_zones = [f"{corridor} Central Sector", "Public Event Zone"]
            desc = f"Simulating major public event / parade near {corridor}."

        return {
            "simulation_label": "SIMULATION",
            "is_simulated": True,
            "simulated_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "request_scenario": {
                "scenario_type": stype,
                "target_corridor": corridor,
                "duration_minutes": req.duration_minutes,
                "severity_factor": req.severity_factor
            },
            "description": desc,
            "projected_impact": {
                "speed_drop_percentage": round(speed_drop_pct, 1),
                "estimated_travel_delay_minutes": travel_delay_mins,
                "projected_congestion_index_pct": round(min(98.0, 45.0 + speed_drop_pct), 1),
                "affected_corridors_list": affected_zones
            },
            "recommended_mitigation": (
                f"SIMULATION ADVISORY: Divert traffic away from {corridor} onto parallel arterial bypass roads. "
                f"Adjust signal timing by +25s on surrounding feeder junctions."
            )
        }
