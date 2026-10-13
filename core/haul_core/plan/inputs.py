"""Build the plan input for a scenario from the road graph and the current equipment availability."""

from __future__ import annotations

from collections.abc import Collection

from ..network.graph import RoadNetwork
from ..scenario.model import Scenario
from .model import PlanDestination, PlanExcavator, PlanInput


def plan_input(
    scenario: Scenario,
    network: RoadNetwork,
    trucks_available: float,
    excavators_down: Collection[str] = (),
) -> PlanInput:
    payload = scenario.fleet.payload_t
    excavators = tuple(
        PlanExcavator(
            id=spec.id,
            material=spec.material,
            dig_rate_tph=0.0 if spec.id in excavators_down else spec.dig_rate_tph * scenario.excavator_utilisation,
            load_minutes=60.0 * payload / spec.dig_rate_tph,
            quality=spec.quality,
        )
        for spec in scenario.excavators
    )
    destinations = tuple(
        PlanDestination(
            id=spec.id,
            accepts=spec.accepts,
            capacity_tph=spec.capacity_tph,
            dump_minutes=spec.dump_minutes,
            min_feed_tph=spec.min_feed_tph,
            blend_target=spec.blend_target,
        )
        for spec in scenario.destinations
    )
    loaded = {
        (e.id, d.id): network.minutes(e.node, d.node, loaded=True)
        for e in scenario.excavators
        for d in scenario.destinations
        if d.accepts == e.material
    }
    empty = {
        (d.id, e.id): network.minutes(d.node, e.node, loaded=False)
        for d in scenario.destinations
        for e in scenario.excavators
    }
    return PlanInput(
        excavators=excavators,
        destinations=destinations,
        loaded_minutes=loaded,
        empty_minutes=empty,
        trucks_available=trucks_available,
        truck_efficiency=scenario.truck_efficiency,
        payload_t=payload,
        band=scenario.quality_band,
    )
