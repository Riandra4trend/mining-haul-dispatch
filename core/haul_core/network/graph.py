"""The haul road graph: directed arcs with length, grade and loaded and empty travel times.

Every road is two-way, so it becomes two arcs. Grade comes from node elevations over the horizontal
length of the drawn polyline, so the map and the travel model can never disagree. Routing uses
Dijkstra on loaded or empty minutes, because a loaded truck and an empty truck can prefer different
roads between the same two points.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from functools import cached_property

import networkx as nx

from ..errors import NetworkDefinitionError, NoRouteError, UnknownNodeError
from .model import Direction, Node, NodeKind, Road
from .speed import traversal_minutes

Point = tuple[float, float]
WEIGHT_LOADED = "minutes_loaded"
WEIGHT_EMPTY = "minutes_empty"


@dataclass(frozen=True)
class Arc:
    road_id: str
    src: str
    dst: str
    length_m: float
    grade_pct: float
    minutes_loaded: float
    minutes_empty: float
    single_lane: bool
    direction: Direction
    points: tuple[Point, ...]

    def minutes(self, loaded: bool) -> float:
        return self.minutes_loaded if loaded else self.minutes_empty


@dataclass(frozen=True)
class Route:
    src: str
    dst: str
    loaded: bool
    arcs: tuple[Arc, ...]

    @cached_property
    def minutes(self) -> float:
        return sum(arc.minutes(self.loaded) for arc in self.arcs)

    @cached_property
    def length_m(self) -> float:
        return sum(arc.length_m for arc in self.arcs)

    @property
    def nodes(self) -> tuple[str, ...]:
        return (self.src, *(arc.dst for arc in self.arcs))


def polyline_length(points: Sequence[Point]) -> float:
    return sum(math.dist(points[i], points[i + 1]) for i in range(len(points) - 1))


class RoadNetwork:
    def __init__(self, nodes: Sequence[Node], roads: Sequence[Road]) -> None:
        self._nodes = {node.id: node for node in nodes}
        if len(self._nodes) != len(nodes):
            raise NetworkDefinitionError("node ids must be unique")
        if len({road.id for road in roads}) != len(roads):
            raise NetworkDefinitionError("road ids must be unique")
        self._roads = {road.id: road for road in roads}
        self._graph = nx.DiGraph()
        self._graph.add_nodes_from(self._nodes)
        self._arcs: dict[tuple[str, str], Arc] = {}
        for road in roads:
            for arc in self._road_arcs(road):
                self._arcs[(arc.src, arc.dst)] = arc
                self._graph.add_edge(
                    arc.src, arc.dst, minutes_loaded=arc.minutes_loaded, minutes_empty=arc.minutes_empty
                )
        if self._nodes and not nx.is_strongly_connected(self._graph):
            raise NetworkDefinitionError("every node must be reachable from every other node")
        self._routes: dict[tuple[str, str, bool], Route] = {}

    def _road_arcs(self, road: Road) -> tuple[Arc, Arc]:
        for end in (road.a, road.b):
            if end not in self._nodes:
                raise NetworkDefinitionError(f"road {road.id} references unknown node {end}", {"road": road.id})
        if road.a == road.b:
            raise NetworkDefinitionError(f"road {road.id} starts and ends at the same node", {"road": road.id})
        a, b = self._nodes[road.a], self._nodes[road.b]
        forward: tuple[Point, ...] = ((a.x, a.y), *road.waypoints, (b.x, b.y))
        horizontal = polyline_length(forward)
        rise = b.z - a.z
        length = math.hypot(horizontal, rise)
        grade = 100.0 * rise / horizontal
        climbing_forward = rise >= 0
        return (
            self._arc(road, a.id, b.id, length, grade, forward, climbing_forward),
            self._arc(road, b.id, a.id, length, -grade, tuple(reversed(forward)), not climbing_forward),
        )

    @staticmethod
    def _arc(road: Road, src: str, dst: str, length: float, grade: float, pts: tuple[Point, ...], up: bool) -> Arc:
        return Arc(
            road_id=road.id,
            src=src,
            dst=dst,
            length_m=length,
            grade_pct=grade,
            minutes_loaded=traversal_minutes(length, grade, True, road.speed_limit_loaded_kmh),
            minutes_empty=traversal_minutes(length, grade, False, road.speed_limit_empty_kmh),
            single_lane=road.single_lane,
            direction=Direction.UP if up else Direction.DOWN,
            points=pts,
        )

    def node(self, node_id: str) -> Node:
        if node_id not in self._nodes:
            raise UnknownNodeError(f"unknown node {node_id}", {"node": node_id})
        return self._nodes[node_id]

    @property
    def nodes(self) -> tuple[Node, ...]:
        return tuple(self._nodes.values())

    @property
    def roads(self) -> tuple[Road, ...]:
        return tuple(self._roads.values())

    def road(self, road_id: str) -> Road:
        return self._roads[road_id]

    def nodes_of(self, kind: NodeKind) -> tuple[Node, ...]:
        return tuple(node for node in self._nodes.values() if node.kind == kind)

    def arc(self, src: str, dst: str) -> Arc:
        return self._arcs[(src, dst)]

    @property
    def single_lane_roads(self) -> tuple[Road, ...]:
        return tuple(road for road in self._roads.values() if road.single_lane)

    def route(self, src: str, dst: str, loaded: bool) -> Route:
        key = (src, dst, loaded)
        cached = self._routes.get(key)
        if cached is not None:
            return cached
        self.node(src)
        self.node(dst)
        weight = WEIGHT_LOADED if loaded else WEIGHT_EMPTY
        try:
            path: list[str] = nx.shortest_path(self._graph, src, dst, weight=weight)
        except nx.NetworkXNoPath as error:
            raise NoRouteError(f"no road from {src} to {dst}", {"src": src, "dst": dst}) from error
        route = Route(src, dst, loaded, tuple(self._arcs[(path[i], path[i + 1])] for i in range(len(path) - 1)))
        self._routes[key] = route
        return route

    def minutes(self, src: str, dst: str, loaded: bool) -> float:
        return 0.0 if src == dst else self.route(src, dst, loaded).minutes
