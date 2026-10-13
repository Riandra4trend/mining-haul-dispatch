import { A } from "@mobily/ts-belt";

export const PALETTE = {
	SAND: "#f6f3ee",
	SURFACE: "#ffffff",
	SURFACE_MUTED: "#faf8f5",
	INK: "#1f2933",
	MUTED: "#6b7280",
	MUTED_STRONG: "#4b5563",
	PRIMARY: "#c2410c",
	PRIMARY_SOFT: "#fdefe7",
	FLOW: "#0f766e",
	FLOW_SOFT: "#dcefec",
	WARNING: "#b45309",
	WARNING_SOFT: "#fef3e2",
	DANGER: "#b91c1c",
	DANGER_SOFT: "#fbe4e4",
} as const;
export type TPaletteKey = keyof typeof PALETTE;

export const TEXT_PAIRS: [TPaletteKey, TPaletteKey][] = [
	["INK", "SAND"],
	["INK", "SURFACE"],
	["MUTED", "SURFACE"],
	["MUTED", "SURFACE_MUTED"],
	["MUTED_STRONG", "SAND"],
	["PRIMARY", "SURFACE"],
	["FLOW", "SURFACE"],
	["WARNING", "SURFACE"],
	["DANGER", "SURFACE"],
	["SURFACE", "PRIMARY"],
	["SURFACE", "FLOW"],
	["PRIMARY", "PRIMARY_SOFT"],
	["FLOW", "FLOW_SOFT"],
	["WARNING", "WARNING_SOFT"],
	["DANGER", "DANGER_SOFT"],
];

export const AA_TEXT_CONTRAST = 4.5;

const HEX_RED = [1, 3] as const;
const HEX_GREEN = [3, 5] as const;
const HEX_BLUE = [5, 7] as const;
const HEX_RADIX = 16;

const channel = (value: number): number => {
	const unit = value / 255;
	return unit <= 0.03928 ? unit / 12.92 : ((unit + 0.055) / 1.055) ** 2.4;
};

export const luminance = (hex: string): number => {
	const red = Number.parseInt(hex.slice(...HEX_RED), HEX_RADIX);
	const green = Number.parseInt(hex.slice(...HEX_GREEN), HEX_RADIX);
	const blue = Number.parseInt(hex.slice(...HEX_BLUE), HEX_RADIX);
	return 0.2126 * channel(red) + 0.7152 * channel(green) + 0.0722 * channel(blue);
};

export const contrastRatio = (foreground: string, background: string): number => {
	const [light, dark] = A.sort(
		[luminance(foreground), luminance(background)],
		(first: number, second: number): number => second - first,
	);
	return ((light ?? 0) + 0.05) / ((dark ?? 0) + 0.05);
};
