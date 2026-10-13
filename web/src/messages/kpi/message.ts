import { KPI, type TKpi } from "../../shared/domain";

export const KPI_MESSAGE = {
	TONNES_PER_HOUR: "Tonnes per hour",
	OF_PLAN: "of plan",
	EXCAVATOR_IDLE: "Excavator idle",
	QUEUE_PER_TRUCK: "Queue per truck",
	FUEL_BAY: "Fuel bay wait",
	PER_REFUEL: "per refuel",
	PAYLOAD_OVER_110: "Loads over 110%",
	OVER_120: "over 120%",
	COAL_BLEND: "Coal blend at ROM",
	KCAL: "kcal/kg GAR",
	ASH: "ash",
	ASH_MAX: "ash at most",
	SHIFT_SO_FAR: "shift so far",
	LIMIT_10: "limit 10%",
	RAMP_STOPS: "Loaded stops mid-climb",
} as const;

export const KPI_LABEL: Record<TKpi, string> = {
	[KPI.TONNES_PER_HOUR]: "Tonnes per hour",
	[KPI.EXCAVATOR_IDLE_PCT]: "Excavator idle (%)",
	[KPI.QUEUE_MIN_PER_TRUCK]: "Queue minutes per truck",
	[KPI.FUEL_BAY_WAIT_MIN]: "Fuel-bay wait per refuel (min)",
	[KPI.PAYLOAD_OVER_110_PCT]: "Loads over 110% of target (%)",
	[KPI.LOADED_RAMP_STOPS]: "Loaded trucks stopped mid-climb",
	[KPI.COAL_IN_BAND_PCT]: "Coal tonnes in quality band (%)",
};

export const KPI_BETTER_HIGH: Record<TKpi, boolean> = {
	[KPI.TONNES_PER_HOUR]: true,
	[KPI.EXCAVATOR_IDLE_PCT]: false,
	[KPI.QUEUE_MIN_PER_TRUCK]: false,
	[KPI.FUEL_BAY_WAIT_MIN]: false,
	[KPI.PAYLOAD_OVER_110_PCT]: false,
	[KPI.LOADED_RAMP_STOPS]: false,
	[KPI.COAL_IN_BAND_PCT]: true,
};
