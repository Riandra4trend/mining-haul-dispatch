"""The synthetic demo pit: four excavators, two waste dumps, a ROM stockpile, one fuel bay, 24 trucks.

Every number here is a synthetic assumption chosen to be plausible for an Indonesian open-pit coal
operation running 90 tonne class rigid trucks. None of it describes a real site.
"""

from __future__ import annotations

from functools import lru_cache

from .demo_layout import demo_areas, demo_nodes, demo_roads
from .model import (
    CoalQuality,
    DestinationSpec,
    ExcavatorSpec,
    FleetSpec,
    FuelBaySpec,
    Material,
    PayloadSource,
    QualityBand,
    Scenario,
)

DEMO_FLEET_SIZE = 24

EXCAVATORS = (
    ExcavatorSpec(
        id="EX-01",
        name="EX-01 coal seam A",
        node="EX-01",
        material=Material.COAL,
        dig_rate_tph=900,
        quality=CoalQuality(cv_kcal_kg=5900, ash_pct=5.8),
        payload_mean=0.97,
        payload_sd=0.05,
    ),
    ExcavatorSpec(
        id="EX-02",
        name="EX-02 coal seam B",
        node="EX-02",
        material=Material.COAL,
        dig_rate_tph=1000,
        quality=CoalQuality(cv_kcal_kg=4850, ash_pct=11.5),
        payload_mean=0.95,
        payload_sd=0.06,
    ),
    ExcavatorSpec(
        id="EX-03",
        name="EX-03 overburden",
        node="EX-03",
        material=Material.OVERBURDEN,
        dig_rate_tph=3000,
        payload_mean=1.04,
        payload_sd=0.075,
    ),
    ExcavatorSpec(
        id="EX-04",
        name="EX-04 overburden",
        node="EX-04",
        material=Material.OVERBURDEN,
        dig_rate_tph=2600,
        payload_mean=1.0,
        payload_sd=0.055,
    ),
)

DESTINATIONS = (
    DestinationSpec(
        id="ROM",
        name="ROM stockpile",
        node="ROM",
        accepts=Material.COAL,
        capacity_tph=2400,
        spots=2,
        dump_minutes=1.2,
        min_feed_tph=1500,
        blend_target=True,
        payload_source=PayloadSource.WEIGHBRIDGE,
    ),
    DestinationSpec(
        id="WD-B",
        name="Disposal Barat",
        node="WD-B",
        accepts=Material.OVERBURDEN,
        capacity_tph=6000,
        spots=4,
        dump_minutes=1.0,
    ),
    DestinationSpec(
        id="WD-IP",
        name="Disposal Dalam Pit",
        node="WD-IP",
        accepts=Material.OVERBURDEN,
        capacity_tph=1500,
        spots=2,
        dump_minutes=1.0,
    ),
)


@lru_cache(maxsize=1)
def demo_scenario() -> Scenario:
    return Scenario(
        name="Synthetic coal pit",
        site="Demo site (synthetic data)",
        nodes=demo_nodes(),
        roads=demo_roads(),
        areas=demo_areas(),
        excavators=EXCAVATORS,
        destinations=DESTINATIONS,
        fuel_bay=FuelBaySpec(node="FUEL", nozzles=2, setup_min=2.5, flow_l_per_min=400),
        fleet=FleetSpec(count=DEMO_FLEET_SIZE, payload_t=90, tare_t=70, tank_l=1200),
        go_line="GO",
        quality_band=QualityBand(cv_min=5300, cv_max=5700, ash_max=9.0),
    )
