import { A } from "@mobily/ts-belt";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { TONE } from "../../components/tone";
import { CONGESTION_LEVEL } from "../../shared/domain";
import { AlertList } from "./_components/alert-list";
import { congestionByRoad } from "./_hooks/use-sensors";
import { feedTiles, trafficTone } from "./_utils/feed-tiles";
import { fakeReport, jamAlert, watchAlert } from "./_utils/sensors.test-data";

describe("site feed tiles", (): void => {
	it("summarise every feed from the parsed report", (): void => {
		const tiles = feedTiles(fakeReport);
		expect(A.map(tiles, (tile): string => tile.value)).toEqual(["2,880", "2", "412", "24", "2"]);
		expect(tiles[0]?.foot).toBe("24 trucks at 1 Hz");
		expect(tiles[3]?.tone).toBe(TONE.WARNING);
	});

	it("colour traffic by the worst alert", (): void => {
		expect(trafficTone([watchAlert, jamAlert])).toBe(TONE.DANGER);
		expect(trafficTone([watchAlert])).toBe(TONE.WARNING);
		expect(trafficTone([])).toBe(TONE.FLOW);
	});

	it("key congestion levels by road for the map", (): void => {
		expect(congestionByRoad([watchAlert, jamAlert])).toEqual({
			"CU-1": CONGESTION_LEVEL.WATCH,
			"CS-1": CONGESTION_LEVEL.CONGESTED,
		});
	});
});

describe("congestion alerts", (): void => {
	it("name the road and the evidence behind each alert", (): void => {
		render(<AlertList alerts={[jamAlert]} />);
		expect(screen.getByText("CS-1")).toBeInTheDocument();
		expect(screen.getByText("Congested")).toBeInTheDocument();
		expect(screen.getByText(/Mean speed 4\.1 km\/h, free speed 15\.9 km\/h/)).toHaveTextContent(
			"CAM-J-PS counts 3",
		);
	});

	it("say so when traffic moves freely", (): void => {
		render(<AlertList alerts={[]} />);
		expect(screen.getByRole("status")).toHaveTextContent("moving freely");
	});
});
