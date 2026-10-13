import type { ReactElement } from "react";
import { match, P } from "ts-pattern";
import { TRUCK_STATE, type TTruckState } from "../../shared/domain";
import styles from "./trucks.module.css";

const RADIUS = 30;
const SQUARE = 54;
const CORNER = 10;

export const truckClass = (state: TTruckState): string =>
	match(state)
		.with(TRUCK_STATE.LOADED, (): string => styles.loaded ?? "")
		.with(TRUCK_STATE.EMPTY, (): string => styles.empty ?? "")
		.with(TRUCK_STATE.WAITING, (): string => styles.waiting ?? "")
		.with(TRUCK_STATE.SERVICE, (): string => styles.service ?? "")
		.with(TRUCK_STATE.DOWN, (): string => styles.down ?? "")
		.exhaustive();

export const truckShape = (state: TTruckState): ReactElement => {
	const className = `${styles.truckBody} ${truckClass(state)}`;
	return match(state)
		.with(
			P.union(TRUCK_STATE.WAITING, TRUCK_STATE.DOWN),
			(): ReactElement => (
				<rect
					className={className}
					x={-SQUARE / 2}
					y={-SQUARE / 2}
					width={SQUARE}
					height={SQUARE}
					rx={CORNER}
				/>
			),
		)
		.with(
			P.union(TRUCK_STATE.LOADED, TRUCK_STATE.EMPTY, TRUCK_STATE.SERVICE),
			(): ReactElement => <circle className={className} r={RADIUS} />,
		)
		.exhaustive();
};
