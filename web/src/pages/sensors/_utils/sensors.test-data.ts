import { CAMERA_KIND, CONGESTION_LEVEL, PAYLOAD_SOURCE } from "../../../shared/domain";
import type { TCongestionAlert, TSensorReport } from "../../../shared/types/sensors";

export const watchAlert: TCongestionAlert = {
	road_id: "CU-1",
	road_name: "Coal ramp Utara, upper segment",
	single_lane: true,
	mean_speed_kmh: 8.5,
	free_speed_kmh: 15.9,
	speed_ratio: 0.53,
	trucks: 4,
	stopped_trucks: 1,
	queue_trucks: 2,
	camera_id: "CAM-J-PU",
	level: CONGESTION_LEVEL.WATCH,
};

export const jamAlert: TCongestionAlert = {
	...watchAlert,
	road_id: "CS-1",
	road_name: "Coal ramp Selatan, upper segment",
	mean_speed_kmh: 4.1,
	speed_ratio: 0.26,
	stopped_trucks: 3,
	queue_trucks: 3,
	camera_id: "CAM-J-PS",
	level: CONGESTION_LEVEL.CONGESTED,
};

export const fakeReport: TSensorReport = {
	time_min: 300,
	synthetic: true,
	window_min: 2,
	gps: {
		rate_hz: 1,
		noise_m: 3,
		fixes: 2880,
		trucks_reporting: 24,
		latest: [
			{
				truck_id: "DT-101",
				x: 1000,
				y: 900,
				speed_kmh: 0,
				heading_deg: 0,
				road_id: "CU-1",
				in_service_zone: false,
			},
		],
	},
	cctv: [
		{
			camera_id: "CAM-EX-01",
			location_id: "EX-01",
			kind: CAMERA_KIND.EXCAVATOR_QUEUE,
			time_min: 300,
			trucks: 2,
			confidence: 0.91,
		},
		{
			camera_id: "CAM-J-PU",
			location_id: "J-PU",
			kind: CAMERA_KIND.INTERSECTION,
			time_min: 300,
			trucks: 3,
			confidence: 0.87,
		},
	],
	fuel: {
		trucks_reporting: 24,
		low_threshold_pct: 25,
		low: 2,
		readings: [
			{ truck_id: "DT-117", percent: 18.4, litres: 221 },
			{ truck_id: "DT-103", percent: 61.0, litres: 732 },
		],
	},
	weighbridge: {
		tickets: 412,
		latest: [
			{
				ticket_id: "WB-00412",
				truck_id: "DT-108",
				time_min: 299.4,
				gross_t: 161.2,
				tare_t: 70,
				net_t: 91.2,
				source: PAYLOAD_SOURCE.WEIGHBRIDGE,
			},
		],
	},
	congestion: [watchAlert, jamAlert],
	thresholds: { watch_ratio: 0.6, jam_ratio: 0.35, queue_confirm: 3 },
};
