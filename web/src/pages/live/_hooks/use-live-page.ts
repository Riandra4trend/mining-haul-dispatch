import { A } from "@mobily/ts-belt";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { match, P } from "ts-pattern";
import { useNetwork } from "../../../app/_hooks/use-network";
import { useLive } from "../../../app/live-context";
import { getJson } from "../../../lib/api-client";
import { API_PATH, decisionPath, QUERY_KEY } from "../../../shared/paths";
import type { TLiveState, TTruck } from "../../../shared/types/live";
import type { TNetwork } from "../../../shared/types/network";
import type { TDecisionDetail, TKpiReport, TSeriesBin } from "../../../shared/types/reports";
import { VIEW } from "../../../shared/view";

const SERIES_REFRESH_MS = 15000;

export type TTruckDecision = { detail: TDecisionDetail | undefined; pending: boolean };

export type TLiveReady = {
	view: typeof VIEW.READY;
	network: TNetwork;
	state: TLiveState;
	series: readonly number[];
	selectedTruck: TTruck | null;
	selectTruck: (id: string | null) => void;
	decision: TTruckDecision;
};

export type TLivePage =
	| { view: typeof VIEW.ERROR; error: unknown; retry: () => void }
	| { view: typeof VIEW.LOADING }
	| TLiveReady;

export const useLivePage = (): TLivePage => {
	const network = useNetwork();
	const live = useLive();
	const [selectedId, setSelectedId] = useState<string | null>(null);
	const kpis = useQuery({
		queryKey: [QUERY_KEY.KPIS],
		queryFn: (): Promise<TKpiReport> => getJson<TKpiReport>(API_PATH.KPIS),
		refetchInterval: SERIES_REFRESH_MS,
	});
	const trucks = live.state?.trucks ?? [];
	const selectedTruck = A.find(trucks, (truck: TTruck): boolean => truck.id === selectedId) ?? null;
	const decisionId = selectedTruck?.last_decision_id ?? null;
	const decision = useQuery({
		queryKey: [QUERY_KEY.DECISION, decisionId],
		queryFn: (): Promise<TDecisionDetail> => getJson<TDecisionDetail>(decisionPath(decisionId ?? 0)),
		enabled: decisionId !== null,
	});
	const selectTruck = (id: string | null): void =>
		setSelectedId((current: string | null): string | null => (current === id ? null : id));
	const retry = (): void => {
		void network.refetch();
		live.retry();
	};
	return match({ network: network.data, state: live.state, error: network.error ?? live.error })
		.with(
			{ network: P.nonNullable, state: P.nonNullable },
			(ready): TLivePage => ({
				view: VIEW.READY,
				network: ready.network,
				state: ready.state,
				series: A.map(kpis.data?.series ?? [], (bin: TSeriesBin): number => bin.tph),
				selectedTruck,
				selectTruck,
				decision: { detail: decision.data, pending: decisionId !== null && decision.isPending },
			}),
		)
		.with({ error: P.nonNullable }, (failed): TLivePage => ({ view: VIEW.ERROR, error: failed.error, retry }))
		.otherwise((): TLivePage => ({ view: VIEW.LOADING }));
};
