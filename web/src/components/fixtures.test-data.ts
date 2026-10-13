import { ACTIVITY, AREA_KIND, MATERIAL, NODE_KIND } from "../shared/domain";
import type { TTruck } from "../shared/types/live";
import type { TNetwork } from "../shared/types/network";

export const fakeNetwork: TNetwork = {
	site: "Demo site (synthetic data)",
	name: "Test pit",
	synthetic: true,
	shift: { start_minute: 360, hours: 12, timezone: "WIB" },
	bounds: { min_x: 0, min_y: 0, max_x: 1000, max_y: 800 },
	nodes: [
		{ id: "EX-01", kind: NODE_KIND.EXCAVATOR, name: "EX-01", x: 100, y: 600, z: -40 },
		{ id: "ROM", kind: NODE_KIND.STOCKPILE, name: "ROM", x: 900, y: 100, z: 0 },
		{ id: "FUEL", kind: NODE_KIND.FUEL_BAY, name: "Fuel bay", x: 500, y: 100, z: 0 },
		{ id: "PB-1", kind: NODE_KIND.PASSING_BAY, name: "Passing bay", x: 300, y: 400, z: -20 },
	],
	roads: [
		{
			id: "R-1",
			name: "Ramp",
			a: "EX-01",
			b: "PB-1",
			single_lane: true,
			points: [
				[100, 600],
				[300, 400],
			],
			length_m: 290,
			grade_pct: 7,
		},
		{
			id: "R-2",
			name: "Road",
			a: "PB-1",
			b: "ROM",
			single_lane: false,
			points: [
				[300, 400],
				[900, 100],
			],
			length_m: 670,
			grade_pct: 3,
		},
	],
	areas: [
		{
			id: "PIT",
			kind: AREA_KIND.PIT,
			name: "Pit",
			points: [
				[0, 300],
				[400, 300],
				[400, 800],
				[0, 800],
			],
		},
	],
	excavators: [
		{
			id: "EX-01",
			name: "EX-01 coal",
			node: "EX-01",
			material: MATERIAL.COAL,
			dig_rate_tph: 900,
			quality: null,
		},
	],
	destinations: [
		{
			id: "ROM",
			name: "ROM stockpile",
			node: "ROM",
			accepts: MATERIAL.COAL,
			capacity_tph: 2400,
			spots: 2,
			min_feed_tph: 1500,
			blend_target: true,
		},
	],
	fuel_bay: { node: "FUEL", nozzles: 2 },
	fleet: { count: 2, payload_t: 90, tank_l: 1200 },
	quality_band: { cv_min: 5300, cv_max: 5700, ash_max: 9 },
};

export const fakeTrucks: TTruck[] = [
	{
		id: "DT-101",
		operator_name: "Agus P.",
		x: 200,
		y: 500,
		heading: 45,
		activity: ACTIVITY.TRAVEL_LOADED,
		loaded: true,
		fuel_pct: 64,
		node: "EX-01",
		road_id: "R-1",
		target: "ROM",
		last_decision_id: 3,
	},
	{
		id: "DT-102",
		operator_name: "Bayu S.",
		x: 900,
		y: 100,
		heading: 0,
		activity: ACTIVITY.DUMPING,
		loaded: true,
		fuel_pct: 41,
		node: "ROM",
		road_id: null,
		target: "ROM",
		last_decision_id: 4,
	},
];
