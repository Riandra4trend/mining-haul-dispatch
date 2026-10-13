import { useQuery } from "@tanstack/react-query";
import { match, P } from "ts-pattern";
import { getJson } from "../../../lib/api-client";
import { COMPARISON_STATUS } from "../../../shared/domain";
import { API_PATH, QUERY_KEY } from "../../../shared/paths";
import type { TAblationView, TComparisonResult, TComparisonView } from "../../../shared/types/reports";
import { VIEW } from "../../../shared/view";

const POLL_MS = 2000;

export type TPoliciesReady = {
	view: typeof VIEW.READY;
	comparison: TComparisonView;
	ablation: TComparisonResult | null;
};

export type TPoliciesState =
	| { view: typeof VIEW.ERROR; error: unknown; retry: () => void }
	| { view: typeof VIEW.LOADING }
	| TPoliciesReady;

export const useComparison = (): TPoliciesState => {
	const comparison = useQuery({
		queryKey: [QUERY_KEY.COMPARISON],
		queryFn: (): Promise<TComparisonView> => getJson<TComparisonView>(API_PATH.COMPARISON),
		refetchInterval: (query): number | false =>
			query.state.data?.status === COMPARISON_STATUS.READY ? false : POLL_MS,
	});
	const ablation = useQuery({
		queryKey: [QUERY_KEY.ABLATION],
		queryFn: (): Promise<TAblationView> => getJson<TAblationView>(API_PATH.ABLATION),
		staleTime: Number.POSITIVE_INFINITY,
	});
	return match({ comparison: comparison.data, error: comparison.error })
		.with(
			{ comparison: P.nonNullable },
			(ready): TPoliciesState => ({
				view: VIEW.READY,
				comparison: ready.comparison,
				ablation: ablation.data?.result ?? null,
			}),
		)
		.with(
			{ error: P.nonNullable },
			(failed): TPoliciesState => ({
				view: VIEW.ERROR,
				error: failed.error,
				retry: (): void => void comparison.refetch(),
			}),
		)
		.otherwise((): TPoliciesState => ({ view: VIEW.LOADING }));
};
