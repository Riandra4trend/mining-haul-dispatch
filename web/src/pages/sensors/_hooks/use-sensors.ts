import { A, D } from "@mobily/ts-belt";
import { useQuery } from "@tanstack/react-query";
import { match, P } from "ts-pattern";
import { useNetwork } from "../../../app/_hooks/use-network";
import { getJson } from "../../../lib/api-client";
import type { TCongestionLevel } from "../../../shared/domain";
import { API_PATH, QUERY_KEY } from "../../../shared/paths";
import type { TNetwork } from "../../../shared/types/network";
import type { TCongestionAlert, TSensorReport } from "../../../shared/types/sensors";
import { VIEW } from "../../../shared/view";

const REFRESH_MS = 5000;

export type TSensorsReady = {
	view: typeof VIEW.READY;
	report: TSensorReport;
	network: TNetwork;
	congestion: Record<string, TCongestionLevel>;
};

export type TSensorsState =
	| { view: typeof VIEW.ERROR; error: unknown; retry: () => void }
	| { view: typeof VIEW.LOADING }
	| TSensorsReady;

export const congestionByRoad = (alerts: readonly TCongestionAlert[]): Record<string, TCongestionLevel> =>
	D.fromPairs(
		A.map(alerts, (alert: TCongestionAlert): [string, TCongestionLevel] => [alert.road_id, alert.level]),
	);

export const useSensorsPage = (): TSensorsState => {
	const network = useNetwork();
	const report = useQuery({
		queryKey: [QUERY_KEY.SENSORS],
		queryFn: (): Promise<TSensorReport> => getJson<TSensorReport>(API_PATH.SENSORS),
		refetchInterval: REFRESH_MS,
	});
	const retry = (): void => {
		void network.refetch();
		void report.refetch();
	};
	return match({ network: network.data, report: report.data, error: network.error ?? report.error })
		.with(
			{ network: P.nonNullable, report: P.nonNullable },
			(ready): TSensorsState => ({
				view: VIEW.READY,
				report: ready.report,
				network: ready.network,
				congestion: congestionByRoad(ready.report.congestion),
			}),
		)
		.with(
			{ error: P.nonNullable },
			(failed): TSensorsState => ({ view: VIEW.ERROR, error: failed.error, retry }),
		)
		.otherwise((): TSensorsState => ({ view: VIEW.LOADING }));
};
