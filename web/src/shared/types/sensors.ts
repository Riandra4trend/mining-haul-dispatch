import type { TCameraKind, TCongestionLevel, TPayloadSource } from "../domain";

export type TGpsFix = {
	truck_id: string;
	x: number;
	y: number;
	speed_kmh: number;
	heading_deg: number;
	road_id: string | null;
	in_service_zone: boolean;
};

export type TGpsFeed = {
	rate_hz: number;
	noise_m: number;
	fixes: number;
	trucks_reporting: number;
	latest: TGpsFix[];
};

export type TCameraCount = {
	camera_id: string;
	location_id: string;
	kind: TCameraKind;
	time_min: number;
	trucks: number;
	confidence: number;
};

export type TFuelReading = { truck_id: string; percent: number; litres: number };

export type TFuelFeed = {
	trucks_reporting: number;
	low_threshold_pct: number;
	low: number;
	readings: TFuelReading[];
};

export type TWeighbridgeTicket = {
	ticket_id: string;
	truck_id: string;
	time_min: number;
	gross_t: number;
	tare_t: number;
	net_t: number;
	source: TPayloadSource;
};

export type TWeighbridgeFeed = { tickets: number; latest: TWeighbridgeTicket[] };

export type TCongestionAlert = {
	road_id: string;
	road_name: string;
	single_lane: boolean;
	mean_speed_kmh: number;
	free_speed_kmh: number;
	speed_ratio: number;
	trucks: number;
	stopped_trucks: number;
	queue_trucks: number;
	camera_id: string | null;
	level: TCongestionLevel;
};

export type TCongestionThresholds = { watch_ratio: number; jam_ratio: number; queue_confirm: number };

export type TSensorReport = {
	time_min: number;
	synthetic: boolean;
	window_min: number;
	gps: TGpsFeed;
	cctv: TCameraCount[];
	fuel: TFuelFeed;
	weighbridge: TWeighbridgeFeed;
	congestion: TCongestionAlert[];
	thresholds: TCongestionThresholds;
};
