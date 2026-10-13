"""Geometry of the synthetic demo pit: nodes, roads and drawn areas.

Every place name is fictional. Coordinates are written on a compact sketch grid and multiplied by
``SCALE`` so the site measures roughly 3.8 by 2.4 kilometres with pit floors 64 to 112 metres deep.
"""

from __future__ import annotations

from ..network.model import Area, AreaKind, Node, NodeKind, Road

SCALE = 1.6

_NODES: tuple[tuple[str, NodeKind, str, float, float, float], ...] = (
    ("GO", NodeKind.GO_LINE, "Go-line", 1060, 200, 0),
    ("FUEL", NodeKind.FUEL_BAY, "Fuel bay", 1250, 190, 0),
    ("J-HUB", NodeKind.JUNCTION, "Simpang Tengah", 1180, 470, 0),
    ("J-NC", NodeKind.JUNCTION, "Crest Pit Utara", 760, 470, 0),
    ("J-SC", NodeKind.JUNCTION, "Crest Pit Selatan", 1400, 760, 0),
    ("WB", NodeKind.WEIGHBRIDGE, "Weighbridge", 1840, 450, 1),
    ("ROM", NodeKind.STOCKPILE, "ROM stockpile", 2140, 430, 4),
    ("WD-B", NodeKind.DUMP, "Disposal Barat", 230, 330, 24),
    ("J-PU", NodeKind.JUNCTION, "Floor Pit Utara", 720, 860, -40),
    ("EX-03", NodeKind.EXCAVATOR, "EX-03 overburden face", 540, 900, -40),
    ("PB-U", NodeKind.PASSING_BAY, "Passing bay Utara", 640, 1010, -54),
    ("EX-01", NodeKind.EXCAVATOR, "EX-01 coal seam A", 520, 1110, -68),
    ("J-PS", NodeKind.JUNCTION, "Floor Pit Selatan", 1330, 1130, -40),
    ("EX-04", NodeKind.EXCAVATOR, "EX-04 overburden face", 1140, 1190, -40),
    ("WD-IP", NodeKind.DUMP, "Disposal Dalam Pit", 1760, 1270, -38),
    ("PB-S", NodeKind.PASSING_BAY, "Passing bay Selatan", 1420, 1290, -55),
    ("EX-02", NodeKind.EXCAVATOR, "EX-02 coal seam B", 1300, 1400, -70),
)

_ROADS: tuple[tuple[str, str, str, str, float, float, bool, tuple[tuple[float, float], ...]], ...] = (
    ("R-GO", "GO", "J-HUB", "Go-line access", 30, 40, False, ((1090, 330),)),
    ("R-FUEL", "FUEL", "J-HUB", "Fuel bay access", 30, 40, False, ((1240, 330),)),
    ("R-GO-FUEL", "GO", "FUEL", "Workshop road", 20, 25, False, ()),
    ("R-NORTH", "J-HUB", "J-NC", "Jalan Utara", 35, 45, False, ((980, 450),)),
    ("R-SOUTH", "J-HUB", "J-SC", "Jalan Selatan", 35, 45, False, ((1300, 600),)),
    ("R-EAST", "J-HUB", "WB", "Jalan Timur", 35, 45, False, ((1500, 420),)),
    ("R-COAL-E", "J-SC", "WB", "Coal road east", 35, 45, False, ((1650, 640),)),
    ("R-ROM", "WB", "ROM", "ROM approach", 25, 30, False, ()),
    ("R-WEST", "J-NC", "WD-B", "Jalan Disposal Barat", 30, 40, False, ((560, 430), (380, 390))),
    ("RAMP-U", "J-NC", "J-PU", "Ramp Pit Utara", 30, 35, False, ((900, 560), (880, 720))),
    ("R-PU-EX03", "J-PU", "EX-03", "EX-03 bench road", 20, 25, False, ()),
    ("CU-1", "J-PU", "PB-U", "Coal ramp Utara, upper segment", 15, 20, True, ()),
    ("CU-2", "PB-U", "EX-01", "Coal ramp Utara, lower segment", 15, 20, True, ()),
    ("RAMP-S", "J-SC", "J-PS", "Ramp Pit Selatan", 30, 35, False, ((1560, 860), (1540, 1040))),
    ("R-PS-EX04", "J-PS", "EX-04", "EX-04 bench road", 20, 25, False, ()),
    ("R-INPIT", "J-PS", "WD-IP", "In-pit dump road", 30, 35, False, ((1560, 1160),)),
    ("CS-1", "J-PS", "PB-S", "Coal ramp Selatan, upper segment", 15, 20, True, ()),
    ("CS-2", "PB-S", "EX-02", "Coal ramp Selatan, lower segment", 15, 20, True, ()),
)

_AREAS: tuple[tuple[str, AreaKind, str, tuple[tuple[float, float], ...]], ...] = (
    (
        "PIT-U",
        AreaKind.PIT,
        "Pit Utara",
        ((420, 560), (700, 520), (960, 600), (980, 860), (820, 1080), (560, 1200), (380, 1080), (360, 760)),
    ),
    ("BENCH-U", AreaKind.BENCH, "Pit Utara floor", ((470, 820), (760, 800), (720, 960), (520, 1150), (430, 980))),
    (
        "PIT-S",
        AreaKind.PIT,
        "Pit Selatan",
        ((1060, 1060), (1380, 930), (1640, 960), (1900, 1180), (1860, 1400), (1460, 1470), (1120, 1420), (1020, 1240)),
    ),
    (
        "BENCH-S",
        AreaKind.BENCH,
        "Pit Selatan floor",
        ((1090, 1150), (1380, 1060), (1500, 1300), (1300, 1440), (1100, 1300)),
    ),
    ("SUMP-S", AreaKind.WATER, "Sump", ((1180, 1340), (1240, 1320), (1250, 1380), (1190, 1395))),
    ("WD-B-AREA", AreaKind.DUMP, "Disposal Barat", ((100, 200), (380, 210), (420, 420), (260, 480), (90, 420))),
    ("WD-IP-AREA", AreaKind.DUMP, "Disposal Dalam Pit", ((1660, 1180), (1860, 1200), (1870, 1350), (1690, 1370))),
    ("ROM-AREA", AreaKind.STOCKPILE, "ROM stockpile", ((2060, 360), (2240, 350), (2260, 510), (2080, 520))),
    ("WORKSHOP", AreaKind.WORKSHOP, "Workshop and go-line", ((980, 130), (1330, 120), (1340, 250), (990, 260))),
)


def _scaled(point: tuple[float, float]) -> tuple[float, float]:
    return (point[0] * SCALE, point[1] * SCALE)


def demo_nodes() -> tuple[Node, ...]:
    return tuple(
        Node(id=nid, kind=kind, name=name, x=x * SCALE, y=y * SCALE, z=z * SCALE) for nid, kind, name, x, y, z in _NODES
    )


def demo_roads() -> tuple[Road, ...]:
    return tuple(
        Road(
            id=rid,
            a=a,
            b=b,
            name=name,
            speed_limit_loaded_kmh=loaded,
            speed_limit_empty_kmh=empty,
            single_lane=single,
            waypoints=tuple(_scaled(point) for point in waypoints),
        )
        for rid, a, b, name, loaded, empty, single, waypoints in _ROADS
    )


def demo_areas() -> tuple[Area, ...]:
    return tuple(
        Area(id=aid, kind=kind, name=name, points=tuple(_scaled(point) for point in points))
        for aid, kind, name, points in _AREAS
    )
