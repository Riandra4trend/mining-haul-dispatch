import { A, D } from "@mobily/ts-belt";
import { type UseQueryResult, useQuery } from "@tanstack/react-query";
import { useSearchParams } from "react-router-dom";
import { match, P } from "ts-pattern";
import { useLive } from "../../../app/live-context";
import { getJson } from "../../../lib/api-client";
import { APP_MESSAGE } from "../../../messages/app/message";
import { DECISION_KIND, type TDecisionKind } from "../../../shared/domain";
import { API_PATH, API_QUERY, decisionPath, QUERY_KEY, SEARCH_PARAM } from "../../../shared/paths";
import type { TTruck } from "../../../shared/types/live";
import type { TDecisionDetail, TDecisionList } from "../../../shared/types/reports";

const LIMIT = 150;
const REFRESH_MS = 5000;
const KINDS: readonly string[] = D.values(DECISION_KIND);

export type TDecisionFilters = { kind: TDecisionKind | null; truck: string | null };

export type TTruckOption = { id: string; label: string };

export type TDecisionsPage = {
	filters: TDecisionFilters;
	trucks: readonly TTruckOption[];
	list: UseQueryResult<TDecisionList>;
	detail: UseQueryResult<TDecisionDetail>;
	selectedId: number | null;
	shiftStartMinute: number;
	select: (id: number) => void;
	setKind: (kind: TDecisionKind | null) => void;
	setTruck: (truck: string | null) => void;
};

const parseKind = (value: string | null): TDecisionKind | null =>
	value !== null && A.includes(KINDS, value) ? (value as TDecisionKind) : null;

const listPath = (filters: TDecisionFilters): string => {
	const query = new URLSearchParams({ [API_QUERY.LIMIT]: String(LIMIT) });
	A.forEach(
		[
			[API_QUERY.KIND, filters.kind],
			[API_QUERY.TRUCK, filters.truck],
		] as const,
		(pair: readonly [string, string | null]): void => {
			match(pair[1])
				.with(P.string, (value: string): void => query.set(pair[0], value))
				.otherwise((): void => undefined);
		},
	);
	return `${API_PATH.DECISIONS}?${query.toString()}`;
};

const truckOption = (truck: TTruck): TTruckOption => ({
	id: truck.id,
	label: truck.operator_name ? `${truck.id}${APP_MESSAGE.SEPARATOR}${truck.operator_name}` : truck.id,
});

export const useDecisionsPage = (): TDecisionsPage => {
	const [params, setParams] = useSearchParams();
	const live = useLive();
	const filters: TDecisionFilters = {
		kind: parseKind(params.get(SEARCH_PARAM.KIND)),
		truck: params.get(SEARCH_PARAM.TRUCK),
	};
	const selectedParam = params.get(SEARCH_PARAM.DECISION);
	const selectedId = selectedParam === null ? null : Number(selectedParam);
	const list = useQuery({
		queryKey: [QUERY_KEY.DECISIONS, filters.kind, filters.truck],
		queryFn: (): Promise<TDecisionList> => getJson<TDecisionList>(listPath(filters)),
		refetchInterval: REFRESH_MS,
	});
	const firstId = list.data?.items[0]?.id ?? null;
	const shownId = selectedId ?? firstId;
	const detail = useQuery({
		queryKey: [QUERY_KEY.DECISION, shownId],
		queryFn: (): Promise<TDecisionDetail> => getJson<TDecisionDetail>(decisionPath(shownId ?? 0)),
		enabled: shownId !== null,
	});
	const update = (key: string, value: string | null): void =>
		setParams((current: URLSearchParams): URLSearchParams => {
			const next = new URLSearchParams(current);
			match(value)
				.with(P.string, (present: string): void => next.set(key, present))
				.otherwise((): void => next.delete(key));
			return next;
		});
	return {
		filters,
		trucks: A.map(live.state?.trucks ?? [], truckOption),
		list,
		detail,
		selectedId: shownId,
		shiftStartMinute: live.state?.shift_start_minute ?? 0,
		select: (id: number): void => update(SEARCH_PARAM.DECISION, String(id)),
		setKind: (kind: TDecisionKind | null): void => update(SEARCH_PARAM.KIND, kind),
		setTruck: (truck: string | null): void => update(SEARCH_PARAM.TRUCK, truck),
	};
};
