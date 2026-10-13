export const ROUTE = {
	LIVE: "/",
	DECISIONS: "/decisions",
	PLAN: "/plan",
	PAYLOAD: "/payload",
	SENSORS: "/sensors",
	POLICIES: "/policies",
} as const;
export type TRoute = (typeof ROUTE)[keyof typeof ROUTE];

export const API_PATH = {
	NETWORK: "/api/network",
	LIVE_STATE: "/api/live/state",
	DECISIONS: "/api/decisions",
	PLAN: "/api/plan",
	WHAT_IF: "/api/plan/what-if",
	KPIS: "/api/kpis",
	PAYLOAD: "/api/payload",
	SENSORS: "/api/sensors",
	COMPARISON: "/api/comparison",
	ABLATION: "/api/comparison/ablation",
	LIVE_SOCKET: "/ws/live",
} as const;

export const QUERY_KEY = {
	NETWORK: "network",
	LIVE: "live",
	DECISIONS: "decisions",
	DECISION: "decision",
	PLAN: "plan",
	KPIS: "kpis",
	PAYLOAD: "payload",
	SENSORS: "sensors",
	COMPARISON: "comparison",
	ABLATION: "ablation",
} as const;

export const API_QUERY = { LIMIT: "limit", KIND: "kind", TRUCK: "truck_id" } as const;

export const SEARCH_PARAM = { DECISION: "decision", KIND: "kind", TRUCK: "truck" } as const;

const SECURE_PROTOCOL = "https:";
const SOCKET_SCHEME = { SECURE: "wss", PLAIN: "ws" } as const;

export const decisionPath = (id: number): string => `${API_PATH.DECISIONS}/${id}`;

export const decisionLink = (id: number): string => `${ROUTE.DECISIONS}?${SEARCH_PARAM.DECISION}=${id}`;

export const socketUrl = (location: Location): string => {
	const scheme = location.protocol === SECURE_PROTOCOL ? SOCKET_SCHEME.SECURE : SOCKET_SCHEME.PLAIN;
	return `${scheme}://${location.host}${API_PATH.LIVE_SOCKET}`;
};
