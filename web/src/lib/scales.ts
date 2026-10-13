import { A } from "@mobily/ts-belt";

export type TScale = (value: number) => number;

type TNiceStep = { below: number; multiplier: number };

const NICE_STEPS: TNiceStep[] = [
	{ below: 1.5, multiplier: 1 },
	{ below: 3, multiplier: 2 },
	{ below: 7, multiplier: 5 },
];

export type TDomain = { min: number; max: number };

export const linearScale = (domain: TDomain, range: TDomain): TScale => {
	const span = domain.max - domain.min;
	return (value: number): number =>
		span === 0 ? range.min : range.min + ((value - domain.min) / span) * (range.max - range.min);
};

export const niceStep = (span: number, ticks: number): number => {
	const raw = span / Math.max(1, ticks);
	const magnitude = 10 ** Math.floor(Math.log10(Math.max(raw, Number.EPSILON)));
	const ratio = raw / magnitude;
	const multiplier = A.find(NICE_STEPS, (step: TNiceStep): boolean => ratio < step.below)?.multiplier ?? 10;
	return multiplier * magnitude;
};

export const niceDomain = (values: number[], ticks = 4, includeZero = false): TDomain => {
	const low = Math.min(...values, ...(includeZero ? [0] : []));
	const high = Math.max(...values, ...(includeZero ? [0] : []));
	if (low === high) {
		return { min: low - 1, max: high + 1 };
	}
	const step = niceStep(high - low, ticks);
	return { min: Math.floor(low / step) * step, max: Math.ceil(high / step) * step };
};

export const tickValues = (domain: TDomain, ticks = 4): readonly number[] => {
	const step = niceStep(domain.max - domain.min, ticks);
	const count = Math.round((domain.max - domain.min) / step);
	return A.makeWithIndex(count + 1, (index: number): number => domain.min + index * step);
};
