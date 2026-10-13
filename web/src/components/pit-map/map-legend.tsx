import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { TRUCK_STATE_LABEL } from "../../messages/domain/message";
import { LIVE_MESSAGE } from "../../messages/live/message";
import { TRUCK_STATE, type TTruckState } from "../../shared/domain";
import styles from "./legend.module.css";
import { truckShape } from "./truck-shape";

const STATES: TTruckState[] = [
	TRUCK_STATE.LOADED,
	TRUCK_STATE.EMPTY,
	TRUCK_STATE.WAITING,
	TRUCK_STATE.SERVICE,
	TRUCK_STATE.DOWN,
];

const SWATCH = 14;

const renderState = (state: TTruckState): ReactElement => (
	<li key={state} className={styles.item}>
		<svg width={SWATCH} height={SWATCH} viewBox="-40 -40 80 80" aria-hidden="true">
			{truckShape(state)}
		</svg>
		{TRUCK_STATE_LABEL[state]}
	</li>
);

export const MapLegend: FC = (): ReactElement => (
	<ul className={styles.legend} aria-label={LIVE_MESSAGE.LEGEND}>
		{A.map(STATES, renderState)}
		<li className={styles.item}>
			<span className={styles.lane} aria-hidden="true" />
			{LIVE_MESSAGE.SINGLE_LANE}
		</li>
		<li className={styles.item}>
			<span className={styles.bay} aria-hidden="true" />
			{LIVE_MESSAGE.PASSING_BAY}
		</li>
	</ul>
);
