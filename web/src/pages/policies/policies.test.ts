import { A } from "@mobily/ts-belt";
import { describe, expect, it } from "vitest";
import { TONE } from "../../components/tone";
import { KPI, POLICY, type TKpi } from "../../shared/domain";
import type { TComparisonResult, TDifference } from "../../shared/types/reports";
import { ablationRows } from "./_components/comparison-results";
import { isImprovement, verdictTone } from "./_utils/verdict";

const difference = (kpi: TKpi, mean: number, conclusive: boolean): TDifference => ({
	policy: POLICY.DYNAMIC_FUEL_RAMP,
	baseline: POLICY.FIXED,
	kpi,
	interval: { mean, low: mean - 1, high: mean + 1, sd: 1, n: 10 },
	conclusive,
});

describe("policy verdicts", (): void => {
	it("read the direction of each measure", (): void => {
		expect(isImprovement(difference(KPI.TONNES_PER_HOUR, 215, true))).toBe(true);
		expect(isImprovement(difference(KPI.FUEL_BAY_WAIT_MIN, -6, true))).toBe(true);
		expect(isImprovement(difference(KPI.QUEUE_MIN_PER_TRUCK, 8.5, true))).toBe(false);
	});

	it("colour clear gains, clear losses and inconclusive results apart", (): void => {
		expect(verdictTone(difference(KPI.TONNES_PER_HOUR, 215, true))).toBe(TONE.FLOW);
		expect(verdictTone(difference(KPI.QUEUE_MIN_PER_TRUCK, 8.5, true))).toBe(TONE.WARNING);
		expect(verdictTone(difference(KPI.COAL_IN_BAND_PCT, -5, false))).toBe(TONE.NEUTRAL);
	});

	it("keep the ablation to throughput, fuel-bay wait and stops mid-climb", (): void => {
		const ablation = {
			differences: A.map(
				[KPI.TONNES_PER_HOUR, KPI.EXCAVATOR_IDLE_PCT, KPI.FUEL_BAY_WAIT_MIN, KPI.LOADED_RAMP_STOPS],
				(kpi: TKpi): TDifference => difference(kpi, 1, false),
			),
		} as unknown as TComparisonResult;
		expect(A.map(ablationRows(ablation), (row: TDifference): TKpi => row.kpi)).toEqual([
			KPI.TONNES_PER_HOUR,
			KPI.FUEL_BAY_WAIT_MIN,
			KPI.LOADED_RAMP_STOPS,
		]);
	});
});
