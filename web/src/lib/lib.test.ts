import { afterEach, describe, expect, it, vi } from "vitest";
import { API_ERROR_CODE } from "../messages/errors/message";
import { ACTIVITY, TRUCK_STATE } from "../shared/domain";
import { EApiError, errorReference, errorText, getJson } from "./api-client";
import {
	clockTime,
	formatMinutes,
	formatNumber,
	formatPercent,
	formatTph,
	NOT_SET,
	shiftProgress,
} from "./format";
import { centroid, pathData, truckState, viewBox } from "./geometry";
import { formatLine, LOG_LEVEL, redact } from "./logger";
import { linearScale, niceDomain, tickValues } from "./scales";

describe("format", (): void => {
	it("formats tonnes per hour, minutes and percent with a placeholder for missing values", (): void => {
		expect(formatTph(6842.4)).toBe("6,842 t/h");
		expect(formatMinutes(3.24)).toBe("3.2 min");
		expect(formatPercent(9.87)).toBe("9.9%");
		expect(formatNumber(null)).toBe(NOT_SET);
	});

	it("turns shift minutes into a wall clock from the 06:00 start", (): void => {
		expect(clockTime(360, 0)).toBe("06:00");
		expect(clockTime(360, 255.9)).toBe("10:15");
		expect(clockTime(360, 1100)).toBe("00:20");
		expect(shiftProgress(360, 720)).toBe(0.5);
	});
});

describe("scales", (): void => {
	it("maps a domain onto a range and picks round ticks", (): void => {
		const scale = linearScale({ min: 0, max: 10 }, { min: 100, max: 200 });
		expect(scale(5)).toBe(150);
		expect(niceDomain([3, 97])).toEqual({ min: 0, max: 100 });
		expect(tickValues({ min: 0, max: 100 }, 4)).toEqual([0, 20, 40, 60, 80, 100]);
	});
});

describe("geometry", (): void => {
	it("builds SVG attributes from site coordinates", (): void => {
		expect(viewBox({ min_x: 10, min_y: 20, max_x: 110, max_y: 70 })).toBe("10 20 100 50");
		expect(
			pathData([
				[0, 0],
				[10, 5],
			]),
		).toBe("M0 0 L10 5");
		expect(
			centroid([
				[0, 0],
				[4, 0],
				[4, 4],
				[0, 4],
			]),
		).toEqual([2, 2]);
	});

	it("groups truck activities into the five map states", (): void => {
		expect(truckState(ACTIVITY.TRAVEL_LOADED)).toBe(TRUCK_STATE.LOADED);
		expect(truckState(ACTIVITY.RAMP_WAIT)).toBe(TRUCK_STATE.WAITING);
		expect(truckState(ACTIVITY.FUELLING)).toBe(TRUCK_STATE.SERVICE);
		expect(truckState(ACTIVITY.DOWN)).toBe(TRUCK_STATE.DOWN);
	});
});

describe("api client", (): void => {
	afterEach((): void => {
		vi.unstubAllGlobals();
		vi.restoreAllMocks();
	});

	it("reads the error envelope into a typed error with the request id", async (): Promise<void> => {
		vi.spyOn(console, "warn").mockImplementation((): void => undefined);
		const body = { error: { code: "decision_not_found", message: "x", details: null, request_id: "req-42" } };
		vi.stubGlobal(
			"fetch",
			vi.fn(async (): Promise<Response> => new Response(JSON.stringify(body), { status: 404 })),
		);
		const failure = await getJson("/api/decisions/9").catch((error: unknown): unknown => error);
		expect(failure).toBeInstanceOf(EApiError);
		expect((failure as EApiError).code).toBe(API_ERROR_CODE.DECISION_NOT_FOUND);
		expect(errorReference(failure)).toBe("req-42");
		expect(errorText(failure)).toContain("not been made yet");
	});

	it("reports an unreachable server as a network error", async (): Promise<void> => {
		vi.spyOn(console, "warn").mockImplementation((): void => undefined);
		vi.stubGlobal(
			"fetch",
			vi.fn(async (): Promise<Response> => Promise.reject(new TypeError("offline"))),
		);
		const failure = await getJson("/api/live/state").catch((error: unknown): unknown => error);
		expect((failure as EApiError).code).toBe(API_ERROR_CODE.NETWORK);
		expect(errorText(new Error("boom"))).toContain("cannot be reached");
	});
});

describe("logger", (): void => {
	it("writes one JSON object with service and version and redacts secrets", (): void => {
		const line = JSON.parse(
			formatLine(LOG_LEVEL.INFO, "test_event", { token: "abc", note: "mail budi@example.test" }),
		);
		expect(line.service).toBe("haul-web");
		expect(line.event).toBe("test_event");
		expect(line.token).toBe("***");
		expect(line.note).not.toContain("example.test");
		expect(redact({ nested: { password: "x" } })).toEqual({ nested: { password: "***" } });
	});

	it("masks Indonesian phone numbers and operator names", (): void => {
		const line = JSON.parse(
			formatLine(LOG_LEVEL.WARN, "radio_call", { note: "call 081234567890", operator_name: "Agus P." }),
		);
		expect(line.note).toBe("call ***");
		expect(line.operator_name).toBe("***");
	});
});
