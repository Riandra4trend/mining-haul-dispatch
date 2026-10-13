import {
	ACTIVITY,
	CAMERA_KIND,
	CONGESTION_LEVEL,
	DECISION_KIND,
	DECISION_METHOD,
	EXCAVATOR_STATE,
	MATERIAL,
	PAYLOAD_BAND,
	PAYLOAD_SOURCE,
	POLICY,
	type TActivity,
	type TCameraKind,
	type TCongestionLevel,
	type TDecisionKind,
	type TDecisionMethod,
	type TExcavatorState,
	type TMaterial,
	type TPayloadBand,
	type TPayloadSource,
	type TPolicy,
	TRUCK_STATE,
	type TTruckState,
} from "../../shared/domain";

export const ACTIVITY_LABEL: Record<TActivity, string> = {
	[ACTIVITY.TRAVEL_EMPTY]: "Returning empty",
	[ACTIVITY.TRAVEL_LOADED]: "Hauling loaded",
	[ACTIVITY.QUEUE_LOAD]: "Queueing to load",
	[ACTIVITY.LOADING]: "Loading",
	[ACTIVITY.QUEUE_DUMP]: "Queueing to dump",
	[ACTIVITY.DUMPING]: "Dumping",
	[ACTIVITY.QUEUE_FUEL]: "Queueing to refuel",
	[ACTIVITY.FUELLING]: "Refuelling",
	[ACTIVITY.RAMP_WAIT]: "Holding at ramp",
	[ACTIVITY.WAITING]: "Standing by",
	[ACTIVITY.DOWN]: "Breakdown",
};

export const TRUCK_STATE_LABEL: Record<TTruckState, string> = {
	[TRUCK_STATE.LOADED]: "Loaded",
	[TRUCK_STATE.EMPTY]: "Empty",
	[TRUCK_STATE.WAITING]: "Waiting",
	[TRUCK_STATE.SERVICE]: "Loading, dumping or fuel",
	[TRUCK_STATE.DOWN]: "Down",
};

export const DECISION_KIND_LABEL: Record<TDecisionKind, string> = {
	[DECISION_KIND.ASSIGN]: "Assign",
	[DECISION_KIND.ROUTE]: "Route",
	[DECISION_KIND.REFUEL]: "Refuel",
	[DECISION_KIND.WAIT]: "Wait",
};

export const DECISION_METHOD_LABEL: Record<TDecisionMethod, string> = {
	[DECISION_METHOD.GREEDY]: "Best net gap",
	[DECISION_METHOD.HUNGARIAN]: "Joint (Hungarian)",
	[DECISION_METHOD.FIXED]: "Fixed loop",
	[DECISION_METHOD.PLAN_SHARE]: "Planned share",
	[DECISION_METHOD.FUEL_POLICY]: "Fuel policy",
};

export const EXCAVATOR_STATE_LABEL: Record<TExcavatorState, string> = {
	[EXCAVATOR_STATE.LOADING]: "Loading",
	[EXCAVATOR_STATE.IDLE]: "Idle",
	[EXCAVATOR_STATE.DOWN]: "Down",
};

export const MATERIAL_LABEL: Record<TMaterial, string> = {
	[MATERIAL.COAL]: "Coal",
	[MATERIAL.OVERBURDEN]: "Overburden",
};

export const POLICY_LABEL: Record<TPolicy, string> = {
	[POLICY.FIXED]: "Fixed assignment",
	[POLICY.DYNAMIC]: "Dynamic dispatch",
	[POLICY.DYNAMIC_FUEL_RAMP]: "Dynamic + fuel + ramp control",
	[POLICY.DYNAMIC_FUEL]: "Dynamic + fuel scheduling",
	[POLICY.DYNAMIC_RAMP]: "Dynamic + ramp control",
};

export const POLICY_SHORT: Record<TPolicy, string> = {
	[POLICY.FIXED]: "Fixed",
	[POLICY.DYNAMIC]: "Dynamic",
	[POLICY.DYNAMIC_FUEL_RAMP]: "Dynamic + fuel + ramp",
	[POLICY.DYNAMIC_FUEL]: "Dynamic + fuel",
	[POLICY.DYNAMIC_RAMP]: "Dynamic + ramp",
};

export const PAYLOAD_BAND_LABEL: Record<TPayloadBand, string> = {
	[PAYLOAD_BAND.UNDER_90]: "Under 90%",
	[PAYLOAD_BAND.FROM_90_TO_100]: "90 to 100%",
	[PAYLOAD_BAND.FROM_100_TO_110]: "100 to 110%",
	[PAYLOAD_BAND.FROM_110_TO_120]: "110 to 120%",
	[PAYLOAD_BAND.OVER_120]: "Over 120%",
};

export const CONGESTION_LEVEL_LABEL: Record<TCongestionLevel, string> = {
	[CONGESTION_LEVEL.WATCH]: "Watch",
	[CONGESTION_LEVEL.CONGESTED]: "Congested",
};

export const CAMERA_KIND_LABEL: Record<TCameraKind, string> = {
	[CAMERA_KIND.EXCAVATOR_QUEUE]: "Loading queue",
	[CAMERA_KIND.FUEL_BAY]: "Fuel bay",
	[CAMERA_KIND.INTERSECTION]: "Intersection",
};

export const PAYLOAD_SOURCE_LABEL: Record<TPayloadSource, string> = {
	[PAYLOAD_SOURCE.WEIGHBRIDGE]: "Weighbridge",
	[PAYLOAD_SOURCE.ONBOARD]: "On-board scale",
};
