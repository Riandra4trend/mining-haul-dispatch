import { A } from "@mobily/ts-belt";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { fakeNetwork, fakeTrucks } from "../../components/fixtures.test-data";
import { TONE } from "../../components/tone";
import type { TLiveState, TTruck } from "../../shared/types/live";
import { TruckDetail } from "./_components/truck-detail";
import { kpiTiles, type TKpiTileSpec } from "./_utils/kpi-tiles";
import { fakeDecision, fakeKpis, fakeState } from "./_utils/live.test-data";

const NO_OP = (): void => undefined;

const withKpis = (changes: Partial<TLiveState["kpis"]>): TLiveState => ({
	...fakeState,
	kpis: { ...fakeKpis, ...changes },
});

const toneOf = (state: TLiveState, key: string): string | undefined =>
	A.find(kpiTiles(state, fakeNetwork.quality_band), (tile: TKpiTileSpec): boolean => tile.key === key)?.tone;

describe("live KPI tiles", (): void => {
	it("flag payloads against the 10/10/20 policy", (): void => {
		expect(toneOf(withKpis({ payload_over_120: 1 }), "payload")).toBe(TONE.DANGER);
		expect(toneOf(withKpis({ payload_over_110_pct: 11.5 }), "payload")).toBe(TONE.WARNING);
		expect(toneOf(fakeState, "payload")).toBe(TONE.FLOW);
	});

	it("warn when production falls below 90 percent of plan", (): void => {
		expect(toneOf(withKpis({ tonnes_per_hour: 6000 }), "tph")).toBe(TONE.WARNING);
		expect(toneOf(fakeState, "tph")).toBe(TONE.NEUTRAL);
	});

	it("show the coal blend against the quality band", (): void => {
		expect(toneOf(fakeState, "blend")).toBe(TONE.FLOW);
		expect(toneOf(withKpis({ blend_ash: 9.6 }), "blend")).toBe(TONE.WARNING);
		expect(toneOf(withKpis({ blend_cv: null }), "blend")).toBe(TONE.NEUTRAL);
	});
});

const truck = fakeTrucks[0] as TTruck;

const renderDetail = (subject: TTruck, pending: boolean, withDetail: boolean): void => {
	render(
		<MemoryRouter>
			<TruckDetail
				truck={subject}
				decision={{ detail: withDetail ? fakeDecision : undefined, pending }}
				onClose={NO_OP}
			/>
		</MemoryRouter>,
	);
};

describe("truck card", (): void => {
	it("shows the operator and the reason for the last dispatch, one click from the full reasoning", (): void => {
		renderDetail(truck, false, true);
		expect(screen.getByText("Agus P.")).toBeInTheDocument();
		expect(screen.getByText(fakeDecision.reason)).toBeInTheDocument();
		expect(screen.getByRole("link", { name: "Open full reasoning" })).toHaveAttribute(
			"href",
			"/decisions?decision=3",
		);
	});

	it("says when the reasoning is still loading", (): void => {
		renderDetail(truck, true, false);
		expect(screen.getByText("Loading the reasoning")).toBeInTheDocument();
	});

	it("says when a truck has not been dispatched yet", (): void => {
		renderDetail({ ...truck, last_decision_id: null }, false, false);
		expect(screen.getByText("No dispatch decision for this truck yet.")).toBeInTheDocument();
	});
});
