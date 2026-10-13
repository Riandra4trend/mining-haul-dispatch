import { A } from "@mobily/ts-belt";
import { type UseMutationResult, useMutation, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { match, P } from "ts-pattern";
import { useNetwork } from "../../../app/_hooks/use-network";
import { getJson, postJson } from "../../../lib/api-client";
import { API_PATH, QUERY_KEY } from "../../../shared/paths";
import type { TNetwork } from "../../../shared/types/network";
import type { TCurrentPlan, TPlan, TWhatIfInput } from "../../../shared/types/reports";
import { VIEW } from "../../../shared/view";

const REFRESH_MS = 10000;
const DEFAULT_TRUCKS = 24;

export type TPlanData = { view: typeof VIEW.READY; plan: TCurrentPlan; network: TNetwork };

export type TPlanState =
	| { view: typeof VIEW.ERROR; error: unknown; retry: () => void }
	| { view: typeof VIEW.LOADING }
	| TPlanData;

export type TWhatIf = {
	input: TWhatIfInput;
	mutation: UseMutationResult<TPlan, Error, TWhatIfInput>;
	setTrucks: (trucks: number) => void;
	toggleDown: (excavatorId: string) => void;
	run: () => void;
};

export type TPlanPage = { state: TPlanState; whatIf: TWhatIf };

const toggled = (ids: readonly string[], id: string): string[] =>
	A.includes(ids, id) ? [...A.reject(ids, (other: string): boolean => other === id)] : [...ids, id];

export const usePlanPage = (): TPlanPage => {
	const network = useNetwork();
	const plan = useQuery({
		queryKey: [QUERY_KEY.PLAN],
		queryFn: (): Promise<TCurrentPlan> => getJson<TCurrentPlan>(API_PATH.PLAN),
		refetchInterval: REFRESH_MS,
	});
	const [chosenTrucks, setChosenTrucks] = useState<number | null>(null);
	const [down, setDown] = useState<string[]>([]);
	const mutation = useMutation({
		mutationFn: (body: TWhatIfInput): Promise<TPlan> => postJson<TPlan>(API_PATH.WHAT_IF, body),
	});
	const input: TWhatIfInput = {
		trucks: chosenTrucks ?? network.data?.fleet.count ?? DEFAULT_TRUCKS,
		excavators_down: down,
	};
	const retry = (): void => {
		void network.refetch();
		void plan.refetch();
	};
	const state = match({ plan: plan.data, network: network.data, error: plan.error ?? network.error })
		.with(
			{ plan: P.nonNullable, network: P.nonNullable },
			(ready): TPlanState => ({ view: VIEW.READY, plan: ready.plan, network: ready.network }),
		)
		.with(
			{ error: P.nonNullable },
			(failed): TPlanState => ({ view: VIEW.ERROR, error: failed.error, retry }),
		)
		.otherwise((): TPlanState => ({ view: VIEW.LOADING }));
	return {
		state,
		whatIf: {
			input,
			mutation,
			setTrucks: setChosenTrucks,
			toggleDown: (excavatorId: string): void =>
				setDown((current: string[]): string[] => toggled(current, excavatorId)),
			run: (): void => mutation.mutate(input),
		},
	};
};
