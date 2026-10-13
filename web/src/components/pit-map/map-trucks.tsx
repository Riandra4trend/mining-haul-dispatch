import { A } from "@mobily/ts-belt";
import type { CSSProperties, FC, KeyboardEvent, ReactElement } from "react";
import { truckState } from "../../lib/geometry";
import { APP_MESSAGE } from "../../messages/app/message";
import { ACTIVITY_LABEL } from "../../messages/domain/message";
import type { TTruck } from "../../shared/types/live";
import { truckShape } from "./truck-shape";
import styles from "./trucks.module.css";

type TMapTrucksProps = {
	trucks: TTruck[];
	selected: string | null;
	onSelect: (id: string) => void;
};

const SELECTED_RADIUS = 48;
const LABEL_OFFSET = -58;
const STACK_SPACING = 95;
const ACTIVATE_KEYS = ["Enter", " "];

const spread = (truck: TTruck, trucks: TTruck[]): [number, number] => {
	const stacked = A.filter(
		trucks,
		(other: TTruck): boolean => other.road_id === null && other.node === truck.node,
	);
	const index = A.getIndexBy(stacked, (other: TTruck): boolean => other.id === truck.id) ?? 0;
	if (truck.road_id !== null || stacked.length < 2 || index < 1) {
		return [truck.x, truck.y];
	}
	const angle = (index / stacked.length) * Math.PI * 2;
	return [truck.x + Math.cos(angle) * STACK_SPACING, truck.y + Math.sin(angle) * STACK_SPACING];
};

export const MapTrucks: FC<TMapTrucksProps> = (props): ReactElement => (
	<g>
		{A.map(props.trucks, (truck: TTruck): ReactElement => {
			const [x, y] = spread(truck, props.trucks);
			const style: CSSProperties = { transform: `translate(${x}px, ${y}px)` };
			const isSelected = props.selected === truck.id;
			const state = truckState(truck.activity);
			return (
				<g
					key={truck.id}
					className={styles.truck}
					style={style}
					onClick={(): void => props.onSelect(truck.id)}
					onKeyDown={(event: KeyboardEvent): void => {
						if (A.includes(ACTIVATE_KEYS, event.key)) {
							props.onSelect(truck.id);
						}
					}}
					role="button"
					tabIndex={0}
					aria-label={`${truck.id}: ${ACTIVITY_LABEL[truck.activity]}`}
				>
					<title>{`${truck.id}${APP_MESSAGE.SEPARATOR}${ACTIVITY_LABEL[truck.activity]}`}</title>
					{isSelected ? <circle className={styles.selectedRing} r={SELECTED_RADIUS} /> : null}
					{truckShape(state)}
					{isSelected ? (
						<text className={styles.truckLabel} textAnchor="middle" y={LABEL_OFFSET}>
							{truck.id}
						</text>
					) : null}
				</g>
			);
		})}
	</g>
);
