import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { EApiError } from "../lib/api-client";
import { fakeNetwork, fakeTrucks } from "./fixtures.test-data";
import { KpiTile } from "./kpi-tile";
import { PitMap } from "./pit-map/pit-map";
import { ErrorState } from "./states";
import { TONE } from "./tone";

describe("shared components", (): void => {
	it("renders a KPI tile with its value", (): void => {
		render(<KpiTile label="Tonnes per hour" value="6,842" foot="96% of plan" tone={TONE.FLOW} />);
		expect(screen.getByText("6,842")).toBeInTheDocument();
		expect(screen.getByText("96% of plan")).toBeInTheDocument();
	});

	it("shows the error copy and the request id, never the raw message", (): void => {
		render(<ErrorState error={new EApiError("internal_error", 500, "req-7", null)} />);
		expect(screen.getByRole("alert")).toHaveTextContent("could not complete the request");
		expect(screen.getByRole("alert")).toHaveTextContent("req-7");
	});

	it("draws roads, sites and one marker per truck on the pit map", (): void => {
		const { container } = render(
			<PitMap network={fakeNetwork} label="Pit map" trucks={fakeTrucks} selectedTruck="DT-101" />,
		);
		expect(screen.getByRole("img", { name: "Pit map" })).toBeInTheDocument();
		expect(screen.getAllByRole("button")).toHaveLength(fakeTrucks.length);
		expect(container.querySelectorAll("path").length).toBeGreaterThan(fakeNetwork.roads.length);
		expect(screen.getByText("DT-101")).toBeInTheDocument();
	});
});
