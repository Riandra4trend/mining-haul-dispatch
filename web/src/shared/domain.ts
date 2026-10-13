export const ACTIVITY = {
	TRAVEL_EMPTY: "travel_empty",
	TRAVEL_LOADED: "travel_loaded",
	QUEUE_LOAD: "queue_load",
	LOADING: "loading",
	QUEUE_DUMP: "queue_dump",
	DUMPING: "dumping",
	QUEUE_FUEL: "queue_fuel",
	FUELLING: "fuelling",
	RAMP_WAIT: "ramp_wait",
	WAITING: "waiting",
	DOWN: "down",
} as const;
export type TActivity = (typeof ACTIVITY)[keyof typeof ACTIVITY];

export const TRUCK_STATE = {
	LOADED: "loaded",
	EMPTY: "empty",
	WAITING: "waiting",
	SERVICE: "service",
	DOWN: "down",
} as const;
export type TTruckState = (typeof TRUCK_STATE)[keyof typeof TRUCK_STATE];

export const DECISION_KIND = { ASSIGN: "assign", ROUTE: "route", REFUEL: "refuel", WAIT: "wait" } as const;
export type TDecisionKind = (typeof DECISION_KIND)[keyof typeof DECISION_KIND];

export const DECISION_METHOD = {
	GREEDY: "greedy",
	HUNGARIAN: "hungarian",
	FIXED: "fixed",
	PLAN_SHARE: "plan_share",
	FUEL_POLICY: "fuel_policy",
} as const;
export type TDecisionMethod = (typeof DECISION_METHOD)[keyof typeof DECISION_METHOD];

export const EXCAVATOR_STATE = { LOADING: "loading", IDLE: "idle", DOWN: "down" } as const;
export type TExcavatorState = (typeof EXCAVATOR_STATE)[keyof typeof EXCAVATOR_STATE];

export const MATERIAL = { COAL: "coal", OVERBURDEN: "overburden" } as const;
export type TMaterial = (typeof MATERIAL)[keyof typeof MATERIAL];

export const POLICY = {
	FIXED: "fixed",
	DYNAMIC: "dynamic",
	DYNAMIC_FUEL_RAMP: "dynamic_fuel_ramp",
	DYNAMIC_FUEL: "dynamic_fuel",
	DYNAMIC_RAMP: "dynamic_ramp",
} as const;
export type TPolicy = (typeof POLICY)[keyof typeof POLICY];

export const CONGESTION_LEVEL = { WATCH: "watch", CONGESTED: "congested" } as const;
export type TCongestionLevel = (typeof CONGESTION_LEVEL)[keyof typeof CONGESTION_LEVEL];

export const CAMERA_KIND = {
	EXCAVATOR_QUEUE: "excavator_queue",
	FUEL_BAY: "fuel_bay",
	INTERSECTION: "intersection",
} as const;
export type TCameraKind = (typeof CAMERA_KIND)[keyof typeof CAMERA_KIND];

export const PAYLOAD_SOURCE = { WEIGHBRIDGE: "weighbridge", ONBOARD: "onboard" } as const;
export type TPayloadSource = (typeof PAYLOAD_SOURCE)[keyof typeof PAYLOAD_SOURCE];

export const KPI = {
	TONNES_PER_HOUR: "tonnes_per_hour",
	EXCAVATOR_IDLE_PCT: "excavator_idle_pct",
	QUEUE_MIN_PER_TRUCK: "queue_min_per_truck",
	FUEL_BAY_WAIT_MIN: "fuel_bay_wait_min",
	PAYLOAD_OVER_110_PCT: "payload_over_110_pct",
	LOADED_RAMP_STOPS: "loaded_ramp_stops",
	COAL_IN_BAND_PCT: "coal_in_band_pct",
} as const;
export type TKpi = (typeof KPI)[keyof typeof KPI];

export const COMPARISON_STATUS = {
	PENDING: "pending",
	RUNNING: "running",
	READY: "ready",
	FAILED: "failed",
} as const;
export type TComparisonStatus = (typeof COMPARISON_STATUS)[keyof typeof COMPARISON_STATUS];

export const PAYLOAD_BAND = {
	UNDER_90: "under_90",
	FROM_90_TO_100: "90_100",
	FROM_100_TO_110: "100_110",
	FROM_110_TO_120: "110_120",
	OVER_120: "over_120",
} as const;
export type TPayloadBand = (typeof PAYLOAD_BAND)[keyof typeof PAYLOAD_BAND];

export const AREA_KIND = {
	PIT: "pit",
	BENCH: "bench",
	DUMP: "dump",
	STOCKPILE: "stockpile",
	WATER: "water",
	WORKSHOP: "workshop",
} as const;
export type TAreaKind = (typeof AREA_KIND)[keyof typeof AREA_KIND];

export const NODE_KIND = {
	EXCAVATOR: "excavator",
	DUMP: "dump",
	STOCKPILE: "stockpile",
	FUEL_BAY: "fuel_bay",
	GO_LINE: "go_line",
	JUNCTION: "junction",
	PASSING_BAY: "passing_bay",
	WEIGHBRIDGE: "weighbridge",
} as const;
export type TNodeKind = (typeof NODE_KIND)[keyof typeof NODE_KIND];

export const STREAM_STATUS = { CONNECTING: "connecting", OPEN: "open", CLOSED: "closed" } as const;
export type TStreamStatus = (typeof STREAM_STATUS)[keyof typeof STREAM_STATUS];

export const SOCKET_MESSAGE = { FRAME: "frame" } as const;

export const DIRECTION = { UP: "up", DOWN: "down" } as const;
export type TDirection = (typeof DIRECTION)[keyof typeof DIRECTION];
