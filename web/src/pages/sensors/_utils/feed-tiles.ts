import { A } from "@mobily/ts-belt";
import { match } from "ts-pattern";
import { TONE, type TTone } from "../../../components/tone";
import { formatNumber, formatPercent } from "../../../lib/format";
import { SENSORS_MESSAGE } from "../../../messages/sensors/message";
import { CONGESTION_LEVEL } from "../../../shared/domain";
import type { TCameraCount, TCongestionAlert, TSensorReport } from "../../../shared/types/sensors";

export type TFeedTile = { key: string; label: string; value: string; foot: string; tone: TTone };

const TILE = { GPS: "gps", CCTV: "cctv", TICKETS: "tickets", FUEL: "fuel", TRAFFIC: "traffic" } as const;

const isJam = (alert: TCongestionAlert): boolean => alert.level === CONGESTION_LEVEL.CONGESTED;

export const trafficTone = (alerts: readonly TCongestionAlert[]): TTone =>
	match({ jams: A.filter(alerts, isJam).length, alerts: alerts.length })
		.when(
			(count): boolean => count.jams > 0,
			(): TTone => TONE.DANGER,
		)
		.when(
			(count): boolean => count.alerts > 0,
			(): TTone => TONE.WARNING,
		)
		.otherwise((): TTone => TONE.FLOW);

export const feedTiles = (report: TSensorReport): TFeedTile[] => {
	const counted = A.reduce(
		report.cctv,
		0,
		(sum: number, camera: TCameraCount): number => sum + camera.trucks,
	);
	const jams = A.filter(report.congestion, isJam).length;
	return [
		{
			key: TILE.GPS,
			label: SENSORS_MESSAGE.GPS,
			value: formatNumber(report.gps.fixes),
			foot: `${formatNumber(report.gps.trucks_reporting)} ${SENSORS_MESSAGE.GPS_FOOT} ${formatNumber(report.gps.rate_hz)} ${SENSORS_MESSAGE.HZ}`,
			tone: TONE.NEUTRAL,
		},
		{
			key: TILE.CCTV,
			label: SENSORS_MESSAGE.CCTV,
			value: formatNumber(report.cctv.length),
			foot: `${formatNumber(counted)} ${SENSORS_MESSAGE.CCTV_FOOT}`,
			tone: TONE.NEUTRAL,
		},
		{
			key: TILE.TICKETS,
			label: SENSORS_MESSAGE.WEIGHBRIDGE,
			value: formatNumber(report.weighbridge.tickets),
			foot: SENSORS_MESSAGE.WEIGHBRIDGE_FOOT,
			tone: TONE.NEUTRAL,
		},
		{
			key: TILE.FUEL,
			label: SENSORS_MESSAGE.FUEL,
			value: formatNumber(report.fuel.trucks_reporting),
			foot: `${formatNumber(report.fuel.low)} ${SENSORS_MESSAGE.FUEL_FOOT} ${formatPercent(report.fuel.low_threshold_pct, 0)}`,
			tone: report.fuel.low > 0 ? TONE.WARNING : TONE.FLOW,
		},
		{
			key: TILE.TRAFFIC,
			label: SENSORS_MESSAGE.TRAFFIC,
			value: formatNumber(report.congestion.length),
			foot: `${formatNumber(jams)} ${SENSORS_MESSAGE.TRAFFIC_FOOT}`,
			tone: trafficTone(report.congestion),
		},
	];
};
