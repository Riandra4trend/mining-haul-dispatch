import type { TComparisonStatus, TKpi, TPayloadBand, TPayloadSource, TPolicy } from "../domain";
import type { TDecisionSummary, TKpis } from "./live";

export type TCandidate = {
	target: string;
	behind_min: number;
	travel_min: number;
	queue_min: number;
	score: number;
	rate_tph: number;
};

export type TDecisionDetail = TDecisionSummary & { candidates: TCandidate[] };

export type TDecisionList = { time_min: number; total: number; items: TDecisionSummary[] };

export type TRouteFlow = {
	excavator_id: string;
	destination_id: string;
	tph: number;
	trucks: number;
	cycle_minutes: number;
};

export type TEmptyFlow = { destination_id: string; excavator_id: string; tph: number; trucks: number };

export type TBinding = { kind: string; subject: string; limit: number };

export type TBlend = {
	destination_id: string;
	tph: number;
	cv_kcal_kg: number;
	ash_pct: number;
	within_band: boolean;
};

export type TPlan = {
	total_tph: number;
	trucks_available: number;
	trucks_effective: number;
	trucks_required: number;
	truck_bound: boolean;
	marginal_truck_tph: number | null;
	routes: TRouteFlow[];
	empty_routes: TEmptyFlow[];
	excavator_tph: Record<string, number>;
	destination_tph: Record<string, number>;
	binding: TBinding[];
	blend: TBlend | null;
	shortfalls: Record<string, number>;
	notes: string[];
	road_flows: Record<string, number>;
};

export type TCurrentPlan = TPlan & { time_min: number; since_min: number; trigger: string };

export type TWhatIfInput = { trucks: number; excavators_down: string[] };

export type TCompliance = {
	loads: number;
	mean_pct: number;
	share_over_110_pct: number;
	count_over_120: number;
	mean_ok: boolean;
	over_110_ok: boolean;
	over_120_ok: boolean;
	compliant: boolean;
	bands: Record<TPayloadBand, number>;
	findings: string[];
};

export type TExcavatorCompliance = TCompliance & { excavator_id: string };

export type THistogramBin = { low_pct: number; high_pct: number; count: number; band: TPayloadBand };

export type TReconciliationRow = {
	excavator_id: string;
	planned_t: number;
	loads: number;
	factor_t: number;
	weighed_t: number;
	variance_vs_plan_pct: number | null;
	factor_vs_weighed_pct: number | null;
};

export type TTicket = {
	ticket_id: string;
	truck_id: string;
	excavator_id: string;
	destination_id: string;
	time_min: number;
	net_t: number;
	source: TPayloadSource;
};

export type TPayloadReport = {
	time_min: number;
	target_t: number;
	overall: TCompliance;
	by_excavator: TExcavatorCompliance[];
	histogram: THistogramBin[];
	reconciliation: TReconciliationRow[];
	recent_tickets: TTicket[];
};

export type TSeriesBin = {
	start_min: number;
	tph: number;
	idle_pct: number;
	fuel_queue_max: number;
	excavator_queue: number;
};

export type TKpiReport = { time_min: number; kpis: TKpis; series: TSeriesBin[] };

export type TInterval = { mean: number; low: number; high: number; sd: number; n: number };

export type TPolicySummary = { policy: TPolicy; kpis: Record<TKpi, TInterval> };

export type TDifference = {
	policy: TPolicy;
	baseline: TPolicy;
	kpi: TKpi;
	interval: TInterval;
	conclusive: boolean;
};

export type TComparisonResult = {
	synthetic: boolean;
	note: string;
	replications: number;
	shift_hours: number;
	trucks: number;
	seed: number;
	baseline: TPolicy;
	policies: TPolicySummary[];
	differences: TDifference[];
};

export type TComparisonView = {
	status: TComparisonStatus;
	source: string | null;
	progress: { done: number; total: number };
	result: TComparisonResult | null;
};

export type TAblationView = { available: boolean; result: TComparisonResult | null };
