import { fakeTrucks } from "../../../components/fixtures.test-data";
import { DECISION_KIND, DECISION_METHOD, POLICY } from "../../../shared/domain";
import type { TKpis, TLiveState } from "../../../shared/types/live";
import type { TDecisionDetail } from "../../../shared/types/reports";

export const fakeKpis: TKpis = {
	hours: 5,
	tonnes: 34000,
	tonnes_per_hour: 6800,
	coal_tph: 1650,
	overburden_tph: 5150,
	loads: 380,
	excavator_idle_pct: 6.2,
	queue_min_per_truck: 41,
	fuel_bay_wait_min: 0.2,
	fuel_bay_max_queue: 1,
	refuels: 9,
	payload_mean_pct: 99.6,
	payload_over_110_pct: 8.4,
	payload_over_120: 0,
	loaded_ramp_stops: 0,
	ramp_wait_min: 52,
	blend_cv: 5390,
	blend_ash: 8.6,
	coal_in_band_pct: 92,
	decisions: 640,
};

export const fakeState: TLiveState = {
	time_min: 300,
	shift_start_minute: 360,
	shift_minutes: 720,
	policy: POLICY.DYNAMIC_FUEL_RAMP,
	synthetic: true,
	trucks: fakeTrucks,
	excavators: [],
	dumps: [],
	fuel_bay: { queue: 0, fuelling: 1, refuels: 9 },
	ramps: [],
	trucks_by_activity: {},
	kpis: fakeKpis,
	plan: {
		since_min: 120,
		trigger: "truck_up",
		total_tph: 6900,
		planned_avg_tph: 6850,
		truck_bound: false,
		notes: [],
	},
	recent_decisions: [],
};

export const fakeDecision: TDecisionDetail = {
	id: 3,
	time_min: 298.5,
	truck_id: "DT-101",
	kind: DECISION_KIND.ASSIGN,
	target: "EX-02",
	method: DECISION_METHOD.GREEDY,
	node: "ROM",
	fuel_pct: 64,
	runner_up: "EX-01",
	batch_size: 1,
	reason: "EX-02 is 12.4 min behind its planned 920 t/h; the truck needs 6.1 min to get there.",
	candidates: [],
};
