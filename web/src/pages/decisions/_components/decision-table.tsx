import { A } from "@mobily/ts-belt";
import type { FC, KeyboardEvent, ReactElement } from "react";
import { StatusPill } from "../../../components/status-pill";
import { kindTone } from "../../../lib/decision-tone";
import { clockTime, NOT_SET } from "../../../lib/format";
import { DECISIONS_MESSAGE } from "../../../messages/decisions/message";
import { DECISION_KIND_LABEL, DECISION_METHOD_LABEL } from "../../../messages/domain/message";
import type { TDecisionSummary } from "../../../shared/types/live";
import styles from "./decisions.module.css";

type TDecisionTableProps = {
	items: TDecisionSummary[];
	selectedId: number | null;
	shiftStartMinute: number;
	onSelect: (id: number) => void;
};

const ENTER = "Enter";

export const DecisionTable: FC<TDecisionTableProps> = (props): ReactElement => (
	<div className={styles.scroll}>
		<table className={styles.table}>
			<thead>
				<tr>
					<th>{DECISIONS_MESSAGE.TIME}</th>
					<th>{DECISIONS_MESSAGE.TRUCK}</th>
					<th>{DECISIONS_MESSAGE.DECISION}</th>
					<th>{DECISIONS_MESSAGE.TARGET}</th>
					<th>{DECISIONS_MESSAGE.METHOD}</th>
				</tr>
			</thead>
			<tbody>
				{A.map(
					props.items,
					(item: TDecisionSummary): ReactElement => (
						<tr
							key={item.id}
							className={`${styles.row} ${item.id === props.selectedId ? styles.selected : ""}`}
							onClick={(): void => props.onSelect(item.id)}
							onKeyDown={(event: KeyboardEvent): void => {
								if (event.key === ENTER) {
									props.onSelect(item.id);
								}
							}}
							tabIndex={0}
							aria-selected={item.id === props.selectedId}
						>
							<td className={styles.mono}>{clockTime(props.shiftStartMinute, item.time_min)}</td>
							<td className={styles.mono}>{item.truck_id}</td>
							<td>
								<StatusPill tone={kindTone(item.kind)} dot={false} label={DECISION_KIND_LABEL[item.kind]} />
							</td>
							<td className={styles.mono}>{item.target ?? NOT_SET}</td>
							<td>{DECISION_METHOD_LABEL[item.method]}</td>
						</tr>
					),
				)}
			</tbody>
		</table>
	</div>
);
