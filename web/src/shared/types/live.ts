import type {
	TActivity,
	TDecisionKind,
	TDecisionMethod,
	TDirection,
	TExcavatorState,
	TMaterial,
	TPolicy,
} from "../domain";

export type TTruck = {
	id: string;
	operator_name: string | null;
	x: number;
	y: number;
	heading: number;
	activity: TActivity;
	loaded: boolean;
	fuel_pct: number;
	node: string;
	road_id: string | null;
	target: string | null;
	last_decision_id: number | null;
};

export type TExcavatorLive = {
	id: string;
	name: string;
	material: TMaterial;
	state: TExcavatorState;
	queue: number;
	planned_tph: number;
	actual_tph: number;
	behind_min: number | null;
	dig_rate_tph: number;
};

export type TKpis = {
	hours: number;
	tonnes: number;
	tonnes_per_hour: number;
	coal_tph: number;
	overburden_tph: number;
	loads: number;
	excavator_idle_pct: number;
	queue_min_per_truck: number;
	fuel_bay_wait_min: number;
	fuel_bay_max_queue: number;
	refuels: number;
	payload_mean_pct: number;
	payload_over_110_pct: number;
	payload_over_120: number;
	loaded_ramp_stops: number;
	ramp_wait_min: number;
	blend_cv: number | null;
	blend_ash: number | null;
	coal_in_band_pct: number;
	decisions: number;
};

export type TDecisionSummary = {
	id: number;
	time_min: number;
	truck_id: string;
	kind: TDecisionKind;
	target: string | null;
	method: TDecisionMethod;
	node: string;
	fuel_pct: number;
	runner_up: string | null;
	batch_size: number;
	reason: string;
};

export type TRampOccupant = { id: string; truck_id: string; direction: TDirection; loaded: boolean };

export type TLivePlan = {
	since_min: number;
	trigger: string;
	total_tph: number;
	planned_avg_tph: number;
	truck_bound: boolean;
	notes: string[];
};

export type TLiveState = {
	time_min: number;
	shift_start_minute: number;
	shift_minutes: number;
	policy: TPolicy;
	synthetic: boolean;
	trucks: TTruck[];
	excavators: TExcavatorLive[];
	dumps: { id: string; queue: number }[];
	fuel_bay: { queue: number; fuelling: number; refuels: number };
	ramps: TRampOccupant[];
	trucks_by_activity: Partial<Record<TActivity, number>>;
	kpis: TKpis;
	plan: TLivePlan;
	recent_decisions: TDecisionSummary[];
};

export type TLiveFrame = TLiveState & { type: string };
