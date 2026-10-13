export const NOT_SET = "-";

const LOCALE = "en-US";
const MINUTES_PER_DAY = 1440;
const UNIT = { TPH: "t/h", T: "t", MIN: "min", PCT: "%", L: "L" } as const;

const numberFormat = (digits: number): Intl.NumberFormat =>
	new Intl.NumberFormat(LOCALE, { minimumFractionDigits: digits, maximumFractionDigits: digits });

export const formatNumber = (value: number | null | undefined, digits = 0): string =>
	value === null || value === undefined || Number.isNaN(value) ? NOT_SET : numberFormat(digits).format(value);

export const formatTph = (value: number | null | undefined): string =>
	value === null || value === undefined ? NOT_SET : `${formatNumber(value)} ${UNIT.TPH}`;

export const formatTonnes = (value: number | null | undefined, digits = 0): string =>
	value === null || value === undefined ? NOT_SET : `${formatNumber(value, digits)} ${UNIT.T}`;

export const formatMinutes = (value: number | null | undefined, digits = 1): string =>
	value === null || value === undefined ? NOT_SET : `${formatNumber(value, digits)} ${UNIT.MIN}`;

export const formatPercent = (value: number | null | undefined, digits = 1): string =>
	value === null || value === undefined ? NOT_SET : `${formatNumber(value, digits)}${UNIT.PCT}`;

export const formatSigned = (value: number, digits = 1): string =>
	`${value > 0 ? "+" : ""}${formatNumber(value, digits)}`;

export const formatSignedPercent = (value: number | null | undefined, digits = 1): string =>
	value === null || value === undefined ? NOT_SET : `${formatSigned(value, digits)}${UNIT.PCT}`;

const pad = (value: number): string => String(value).padStart(2, "0");

export const clockTime = (shiftStartMinute: number, timeMin: number): string => {
	const total = Math.floor(shiftStartMinute + timeMin) % MINUTES_PER_DAY;
	return `${pad(Math.floor(total / 60))}:${pad(total % 60)}`;
};

export const clockTimeWithSeconds = (shiftStartMinute: number, timeMin: number): string => {
	const seconds = Math.floor((timeMin - Math.floor(timeMin)) * 60);
	return `${clockTime(shiftStartMinute, timeMin)}:${pad(seconds)}`;
};

export const shiftProgress = (timeMin: number, shiftMinutes: number): number =>
	shiftMinutes > 0 ? Math.min(1, Math.max(0, timeMin / shiftMinutes)) : 0;
