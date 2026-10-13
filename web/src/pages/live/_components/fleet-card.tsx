import { A, D } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { formatNumber } from "../../../lib/format";
import { ACTIVITY_LABEL } from "../../../messages/domain/message";
import { LIVE_MESSAGE } from "../../../messages/live/message";
import type { TActivity } from "../../../shared/domain";
import type { TLiveState } from "../../../shared/types/live";
import styles from "./card.module.css";

type TFleetCardProps = { state: TLiveState };

type TActivityCount = [TActivity, number];

export const fleetRows = (state: TLiveState): readonly TActivityCount[] =>
	A.sort(
		D.toPairs(state.trucks_by_activity as Record<TActivity, number>) as TActivityCount[],
		(first: TActivityCount, second: TActivityCount): number => second[1] - first[1],
	);

export const FleetCard: FC<TFleetCardProps> = (props): ReactElement => (
	<Panel title={LIVE_MESSAGE.FLEET_TITLE}>
		<div className={styles.body}>
			<dl className={styles.facts}>
				{A.map(
					fleetRows(props.state),
					(row: TActivityCount): ReactElement => (
						<div key={row[0]}>
							<dt>{ACTIVITY_LABEL[row[0]]}</dt>
							<dd className={styles.value}>{formatNumber(row[1])}</dd>
						</div>
					),
				)}
			</dl>
			<p className={styles.hint}>{LIVE_MESSAGE.SELECT_HINT}</p>
		</div>
	</Panel>
);
