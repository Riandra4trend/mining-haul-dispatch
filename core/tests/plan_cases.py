"""Small plan instances whose optimum can be worked out by hand."""

from __future__ import annotations

from haul_core.plan.model import PlanDestination, PlanExcavator, PlanInput
from haul_core.scenario.model import CoalQuality, Material, QualityBand

COAL = Material.COAL
OB = Material.OVERBURDEN


def single_route(dig: float, capacity: float, trucks: float, efficiency: float = 1.0) -> PlanInput:
    return PlanInput(
        excavators=(PlanExcavator("E1", OB, dig, load_minutes=6.0),),
        destinations=(PlanDestination("D1", OB, capacity, dump_minutes=1.0),),
        loaded_minutes={("E1", "D1"): 10.0},
        empty_minutes={("D1", "E1"): 8.0},
        trucks_available=trucks,
        truck_efficiency=efficiency,
        payload_t=100.0,
    )


def two_faces_one_dump(capacity: float) -> PlanInput:
    return PlanInput(
        excavators=(PlanExcavator("E1", OB, 1000, 6.0), PlanExcavator("E2", OB, 1000, 6.0)),
        destinations=(PlanDestination("D1", OB, capacity, 1.0),),
        loaded_minutes={("E1", "D1"): 5.0, ("E2", "D1"): 5.0},
        empty_minutes={("D1", "E1"): 4.0, ("D1", "E2"): 4.0},
        trucks_available=100,
        truck_efficiency=1.0,
        payload_t=100.0,
    )


def blend_case(cv_min: float, cv_max: float, ash_max: float = 20.0, min_feed: float = 0.0) -> PlanInput:
    return PlanInput(
        excavators=(
            PlanExcavator("HI", COAL, 1000, 6.0, CoalQuality(cv_kcal_kg=6000, ash_pct=5.0)),
            PlanExcavator("LO", COAL, 1000, 6.0, CoalQuality(cv_kcal_kg=5000, ash_pct=12.0)),
        ),
        destinations=(PlanDestination("ROM", COAL, 5000, 1.0, min_feed_tph=min_feed, blend_target=True),),
        loaded_minutes={("HI", "ROM"): 5.0, ("LO", "ROM"): 5.0},
        empty_minutes={("ROM", "HI"): 4.0, ("ROM", "LO"): 4.0},
        trucks_available=100,
        truck_efficiency=1.0,
        payload_t=100.0,
        band=QualityBand(cv_min=cv_min, cv_max=cv_max, ash_max=ash_max),
    )


def crossing_case(trucks: float) -> PlanInput:
    """A coal face C sits beside the waste dump W and an overburden face O beside the stockpile S.

    Each face may only dump at the far destination, so the cheap empty return is to the other face.
    Crossing needs 3.0 trucks for 1,200 t/h; returning to the own face would need 4.8.
    """

    return PlanInput(
        excavators=(PlanExcavator("C", COAL, 600, 3.0), PlanExcavator("O", OB, 600, 3.0)),
        destinations=(PlanDestination("S", COAL, 600, 1.0), PlanDestination("W", OB, 600, 1.0)),
        loaded_minutes={("C", "S"): 10.0, ("O", "W"): 10.0},
        empty_minutes={("S", "C"): 10.0, ("S", "O"): 1.0, ("W", "C"): 1.0, ("W", "O"): 10.0},
        trucks_available=trucks,
        truck_efficiency=1.0,
        payload_t=100.0,
    )
