export const VIEW = { ERROR: "error", LOADING: "loading", READY: "ready" } as const;
export type TView = (typeof VIEW)[keyof typeof VIEW];
