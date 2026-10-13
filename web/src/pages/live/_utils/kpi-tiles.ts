import { match } from "ts-pattern";
import { TONE, type TTone } from "../../../components/tone";
import { formatMinutes, formatNumber, formatPercent, NOT_SET } from "../../../lib/format";
import { KPI_MESSAGE } from "../../../messages/kpi/message";
import type { TLiveState } from "../../../shared/types/live";
import type { TQualityBand } from "../../../shared/types/network";

export type TKpiTileSpec = {
	key: string;
	label: string;
	value: string;
	foot: string;
	tone: TTone;
	spark: boolean;
};

const TILE = {
	TPH: "tph",
	IDLE: "idle",
	QUEUE: "queue",
	FUEL: "fuel",
	PAYLOAD: "payload",
	BLEND: "blend",
} as const;

const IDLE_WARN_PCT = 15;
const QUEUE_WARN_MIN = 90;
const FUEL_WARN_MIN = 4;
const OVER_110_LIMIT_PCT = 10;
const PLAN_WARN_SHARE = 0.9;

const blendTone = (state: TLiveState, band: TQualityBand | undefined): TTone => {
	const cv = state.kpis.blend_cv;
	const ash = state.kpis.blend_ash;
	if (cv === null || ash === null || band === undefined) {
		return TONE.NEUTRAL;
	}
	const inside = cv >= band.cv_min && cv <= band.cv_max && ash <= band.ash_max;
	return inside ? TONE.FLOW : TONE.WARNING;
};

const payloadTone = (over120: number, over110Pct: number): TTone =>
	match({ over120, over110Pct })
		.when(
			(value): boolean => value.over120 > 0,
			(): TTone => TONE.DANGER,
		)
		.when(
			(value): boolean => value.over110Pct > OVER_110_LIMIT_PCT,
			(): TTone => TONE.WARNING,
		)
		.otherwise((): TTone => TONE.FLOW);

export const kpiTiles = (state: TLiveState, band: TQualityBand | undefined): TKpiTileSpec[] => {
	const k = state.kpis;
	const share = state.plan.planned_avg_tph > 0 ? k.tonnes_per_hour / state.plan.planned_avg_tph : 0;
	return [
		{
			key: TILE.TPH,
			label: KPI_MESSAGE.TONNES_PER_HOUR,
			value: formatNumber(k.tonnes_per_hour),
			foot: `${formatPercent(share * 100, 0)} ${KPI_MESSAGE.OF_PLAN}`,
			tone: share >= PLAN_WARN_SHARE ? TONE.NEUTRAL : TONE.WARNING,
			spark: true,
		},
		{
			key: TILE.IDLE,
			label: KPI_MESSAGE.EXCAVATOR_IDLE,
			value: formatPercent(k.excavator_idle_pct),
			foot: KPI_MESSAGE.SHIFT_SO_FAR,
			tone: k.excavator_idle_pct > IDLE_WARN_PCT ? TONE.WARNING : TONE.NEUTRAL,
			spark: false,
		},
		{
			key: TILE.QUEUE,
			label: KPI_MESSAGE.QUEUE_PER_TRUCK,
			value: formatMinutes(k.queue_min_per_truck, 0),
			foot: KPI_MESSAGE.SHIFT_SO_FAR,
			tone: k.queue_min_per_truck > QUEUE_WARN_MIN ? TONE.WARNING : TONE.NEUTRAL,
			spark: false,
		},
		{
			key: TILE.FUEL,
			label: KPI_MESSAGE.FUEL_BAY,
			value: formatMinutes(k.fuel_bay_wait_min),
			foot: `${KPI_MESSAGE.PER_REFUEL}, ${formatNumber(k.refuels)}`,
			tone: k.fuel_bay_wait_min > FUEL_WARN_MIN ? TONE.WARNING : TONE.FLOW,
			spark: false,
		},
		{
			key: TILE.PAYLOAD,
			label: KPI_MESSAGE.PAYLOAD_OVER_110,
			value: formatPercent(k.payload_over_110_pct),
			foot: `${formatNumber(k.payload_over_120)} ${KPI_MESSAGE.OVER_120}`,
			tone: payloadTone(k.payload_over_120, k.payload_over_110_pct),
			spark: false,
		},
		{
			key: TILE.BLEND,
			label: KPI_MESSAGE.COAL_BLEND,
			value: k.blend_cv === null ? NOT_SET : formatNumber(k.blend_cv),
			foot: `${KPI_MESSAGE.KCAL}, ${KPI_MESSAGE.ASH} ${formatPercent(k.blend_ash)}`,
			tone: blendTone(state, band),
			spark: false,
		},
	];
};
