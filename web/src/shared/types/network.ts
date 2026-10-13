import type { TAreaKind, TMaterial, TNodeKind } from "../domain";

export type TPoint = [number, number];

export type TNode = { id: string; kind: TNodeKind; name: string; x: number; y: number; z: number };

export type TRoad = {
	id: string;
	name: string;
	a: string;
	b: string;
	single_lane: boolean;
	points: TPoint[];
	length_m: number;
	grade_pct: number;
};

export type TArea = { id: string; kind: TAreaKind; name: string; points: TPoint[] };

export type TCoalQuality = { cv_kcal_kg: number; ash_pct: number };

export type TExcavatorSpec = {
	id: string;
	name: string;
	node: string;
	material: TMaterial;
	dig_rate_tph: number;
	quality: TCoalQuality | null;
};

export type TDestinationSpec = {
	id: string;
	name: string;
	node: string;
	accepts: TMaterial;
	capacity_tph: number;
	spots: number;
	min_feed_tph: number;
	blend_target: boolean;
};

export type TBounds = { min_x: number; min_y: number; max_x: number; max_y: number };

export type TQualityBand = { cv_min: number; cv_max: number; ash_max: number };

export type TNetwork = {
	site: string;
	name: string;
	synthetic: boolean;
	shift: { start_minute: number; hours: number; timezone: string };
	bounds: TBounds;
	nodes: TNode[];
	roads: TRoad[];
	areas: TArea[];
	excavators: TExcavatorSpec[];
	destinations: TDestinationSpec[];
	fuel_bay: { node: string; nozzles: number };
	fleet: { count: number; payload_t: number; tank_l: number };
	quality_band: TQualityBand;
};
