import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { StatusPill } from "../../../components/status-pill";
import { TableScroll } from "../../../components/table-scroll";
import { formatNumber, formatSigned } from "../../../lib/format";
import { APP_MESSAGE } from "../../../messages/app/message";
import { POLICY_SHORT } from "../../../messages/domain/message";
import { KPI_LABEL } from "../../../messages/kpi/message";
import { POLICIES_MESSAGE } from "../../../messages/policies/message";
import type { TDifference } from "../../../shared/types/reports";
import { verdictTone } from "../_utils/verdict";
import styles from "./policies.module.css";

type TDifferenceTableProps = { title: string; differences: readonly TDifference[]; note?: string };

const renderRow = (difference: TDifference): ReactElement => (
	<tr key={`${difference.policy}${difference.kpi}`}>
		<td>{POLICY_SHORT[difference.policy]}</td>
		<td>{KPI_LABEL[difference.kpi]}</td>
		<td className={styles.num}>{formatSigned(difference.interval.mean)}</td>
		<td className={styles.num}>
			{formatNumber(difference.interval.low, 1)}
			{APP_MESSAGE.RANGE_JOIN}
			{formatNumber(difference.interval.high, 1)}
		</td>
		<td>
			<StatusPill
				tone={verdictTone(difference)}
				label={difference.conclusive ? POLICIES_MESSAGE.CONCLUSIVE : POLICIES_MESSAGE.INCONCLUSIVE}
			/>
		</td>
	</tr>
);

export const DifferenceTable: FC<TDifferenceTableProps> = (props): ReactElement => (
	<Panel title={props.title} flush>
		{props.note ? <p className={styles.tableNote}>{props.note}</p> : null}
		<TableScroll>
			<table className={styles.table}>
				<thead>
					<tr>
						<th>{POLICIES_MESSAGE.POLICY}</th>
						<th>{POLICIES_MESSAGE.KPI}</th>
						<th className={styles.num}>{POLICIES_MESSAGE.DIFFERENCE}</th>
						<th className={styles.num}>{POLICIES_MESSAGE.INTERVAL}</th>
						<th>{POLICIES_MESSAGE.VERDICT}</th>
					</tr>
				</thead>
				<tbody>{A.map(props.differences, renderRow)}</tbody>
			</table>
		</TableScroll>
	</Panel>
);
