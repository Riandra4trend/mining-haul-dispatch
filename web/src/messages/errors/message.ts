export const API_ERROR_CODE = {
	NETWORK: "network_error",
	INVALID_RESPONSE: "invalid_response",
	NOT_FOUND: "not_found",
	DECISION_NOT_FOUND: "decision_not_found",
	VALIDATION: "validation_error",
	UNAVAILABLE: "service_unavailable",
	INTERNAL: "internal_error",
	UNKNOWN_EXCAVATOR: "unknown_excavator",
} as const;
export type TApiErrorCode = (typeof API_ERROR_CODE)[keyof typeof API_ERROR_CODE];

export const ERROR_MESSAGE = {
	TITLE: "Something went wrong",
	RETRY: "Try again",
	RELOAD: "Reload the page",
	RENDER: "This screen could not be drawn. Reloading usually fixes it.",
	REFERENCE: "Reference",
	NOT_FOUND_TITLE: "Page not found",
	NOT_FOUND_HINT: "This address is not part of the dispatch console.",
	BACK_TO_LIVE: "Back to live dispatch",
	[API_ERROR_CODE.NETWORK]: "The dispatch server cannot be reached. Check that the API is running.",
	[API_ERROR_CODE.INVALID_RESPONSE]: "The server sent an answer this screen cannot read.",
	[API_ERROR_CODE.NOT_FOUND]: "This item does not exist.",
	[API_ERROR_CODE.DECISION_NOT_FOUND]: "This decision has not been made yet in the replayed shift.",
	[API_ERROR_CODE.VALIDATION]: "Some values are out of range.",
	[API_ERROR_CODE.UNAVAILABLE]: "The dispatch server is still starting. It will be ready in a few seconds.",
	[API_ERROR_CODE.INTERNAL]: "The server could not complete the request.",
	[API_ERROR_CODE.UNKNOWN_EXCAVATOR]: "One of the chosen excavators does not exist.",
	FALLBACK: "The request could not be completed.",
} as const;
