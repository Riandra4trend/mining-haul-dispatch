import { A, D } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { pathData } from "../../lib/geometry";
import { CONGESTION_LEVEL, DIRECTION, type TCongestionLevel } from "../../shared/domain";
import type { TRampOccupant } from "../../shared/types/live";
import type { TNetwork, TRoad } from "../../shared/types/network";
import styles from "./map.module.css";

type TMapOverlaysProps = {
	network: TNetwork;
	ramps: TRampOccupant[];
	roadFlows?: Record<string, number>;
	congestion?: Record<string, TCongestionLevel>;
};

const MIN_FLOW_WIDTH = 10;
const MAX_FLOW_WIDTH = 60;

const flowWidth = (tph: number, max: number): number =>
	MIN_FLOW_WIDTH + (MAX_FLOW_WIDTH - MIN_FLOW_WIDTH) * Math.sqrt(tph / Math.max(max, 1));

const congestionClass = (level: TCongestionLevel): string =>
	match(level)
		.with(CONGESTION_LEVEL.WATCH, (): string => styles.congestionWatch ?? "")
		.with(CONGESTION_LEVEL.CONGESTED, (): string => styles.congestionJam ?? "")
		.exhaustive();

export const MapOverlays: FC<TMapOverlaysProps> = (props): ReactElement => {
	const flows = props.roadFlows ?? {};
	const congestion = props.congestion ?? {};
	const peak = Math.max(0, ...D.values(flows));
	const busy = (road: TRoad): TRampOccupant | undefined =>
		A.find(props.ramps, (ramp: TRampOccupant): boolean => ramp.id === road.id) ?? undefined;
	const flowing = A.filter(props.network.roads, (road: TRoad): boolean => (flows[road.id] ?? 0) > 0);
	const congested = A.filter(
		props.network.roads,
		(road: TRoad): boolean => congestion[road.id] !== undefined,
	);
	return (
		<g>
			{A.map(
				congested,
				(road: TRoad): ReactElement => (
					<path
						key={road.id}
						className={congestionClass(congestion[road.id] ?? CONGESTION_LEVEL.WATCH)}
						d={pathData(road.points)}
					/>
				),
			)}
			{A.map(
				flowing,
				(road: TRoad): ReactElement => (
					<path
						key={road.id}
						className={styles.flow}
						d={pathData(road.points)}
						strokeWidth={flowWidth(flows[road.id] ?? 0, peak)}
					/>
				),
			)}
			{A.map(props.network.roads, (road: TRoad): ReactElement | null => {
				const occupant = busy(road);
				const busyClass = occupant?.direction === DIRECTION.UP ? styles.laneBusyUp : styles.laneBusyDown;
				return occupant ? <path key={road.id} className={busyClass} d={pathData(road.points)} /> : null;
			})}
		</g>
	);
};
