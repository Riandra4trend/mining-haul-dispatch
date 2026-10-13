import { type UseQueryResult, useQuery } from "@tanstack/react-query";
import { getJson } from "../../lib/api-client";
import { API_PATH, QUERY_KEY } from "../../shared/paths";
import type { TNetwork } from "../../shared/types/network";

export const useNetwork = (): UseQueryResult<TNetwork> =>
	useQuery({
		queryKey: [QUERY_KEY.NETWORK],
		queryFn: (): Promise<TNetwork> => getJson<TNetwork>(API_PATH.NETWORK),
		staleTime: Number.POSITIVE_INFINITY,
	});
