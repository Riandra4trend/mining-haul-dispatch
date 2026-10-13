export const TONE = {
	NEUTRAL: "neutral",
	PRIMARY: "primary",
	FLOW: "flow",
	WARNING: "warning",
	DANGER: "danger",
} as const;
export type TTone = (typeof TONE)[keyof typeof TONE];
