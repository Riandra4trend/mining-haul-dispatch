import { useQuery } from "@tanstack/react-query";
import { match, P } from "ts-pattern";
import { useNetwork } from "../../../app/_hooks/use-network";
import { getJson } from "../../../lib/api-client";
import { API_PATH, QUERY_KEY } from "../../../shared/paths";
import type { TPayloadReport } from "../../../shared/types/reports";
import { VIEW } from "../../../shared/view";

const REFRESH_MS = 10000;
const DEFAULT_SHIFT_START = 360;

export type TPayloadReady = { view: typeof VIEW.READY; report: TPayloadReport; shiftStartMinute: number };

export type TPayloadPage =
	| { view: typeof VIEW.ERROR; error: unknown; retry: () => void }
	| { view: typeof VIEW.LOADING }
	| TPayloadReady;

export const usePayloadPage = (): TPayloadPage => {
	const network = useNetwork();
	const report = useQuery({
		queryKey: [QUERY_KEY.PAYLOAD],
		queryFn: (): Promise<TPayloadReport> => getJson<TPayloadReport>(API_PATH.PAYLOAD),
		refetchInterval: REFRESH_MS,
	});
	const shiftStartMinute = network.data?.shift.start_minute ?? DEFAULT_SHIFT_START;
	return match({ report: report.data, error: report.error })
		.with(
			{ report: P.nonNullable },
			(ready): TPayloadPage => ({ view: VIEW.READY, report: ready.report, shiftStartMinute }),
		)
		.with(
			{ error: P.nonNullable },
			(failed): TPayloadPage => ({
				view: VIEW.ERROR,
				error: failed.error,
				retry: (): void => void report.refetch(),
			}),
		)
		.otherwise((): TPayloadPage => ({ view: VIEW.LOADING }));
};
