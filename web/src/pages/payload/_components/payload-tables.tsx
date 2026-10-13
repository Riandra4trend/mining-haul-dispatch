import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { StatusPill } from "../../../components/status-pill";
import { TableScroll } from "../../../components/table-scroll";
import { TONE } from "../../../components/tone";
import { formatNumber, formatPercent, formatSignedPercent } from "../../../lib/format";
import { PAYLOAD_MESSAGE } from "../../../messages/payload/message";
import type { TExcavatorCompliance, TReconciliationRow } from "../../../shared/types/reports";
import styles from "./payload.module.css";

type TPayloadTablesProps = {
	byExcavator: TExcavatorCompliance[];
	reconciliation: TReconciliationRow[];
};

export const PayloadTables: FC<TPayloadTablesProps> = (props): ReactElement => (
	<>
		<Panel title={PAYLOAD_MESSAGE.BY_EXCAVATOR} flush>
			<TableScroll>
				<table className={styles.table}>
					<thead>
						<tr>
							<th>{PAYLOAD_MESSAGE.EXCAVATOR}</th>
							<th className={styles.num}>{PAYLOAD_MESSAGE.LOADS}</th>
							<th className={styles.num}>{PAYLOAD_MESSAGE.MEAN}</th>
							<th className={styles.num}>{PAYLOAD_MESSAGE.OVER_110}</th>
							<th className={styles.num}>{PAYLOAD_MESSAGE.OVER_120}</th>
							<th />
						</tr>
					</thead>
					<tbody>
						{A.map(
							props.byExcavator,
							(row: TExcavatorCompliance): ReactElement => (
								<tr key={row.excavator_id}>
									<td className={styles.mono}>{row.excavator_id}</td>
									<td className={styles.num}>{formatNumber(row.loads)}</td>
									<td className={styles.num}>{formatPercent(row.mean_pct)}</td>
									<td className={styles.num}>{formatPercent(row.share_over_110_pct)}</td>
									<td className={styles.num}>{formatNumber(row.count_over_120)}</td>
									<td>
										<StatusPill
											tone={row.compliant ? TONE.FLOW : TONE.DANGER}
											label={row.compliant ? PAYLOAD_MESSAGE.PASS : PAYLOAD_MESSAGE.FAIL}
										/>
									</td>
								</tr>
							),
						)}
					</tbody>
				</table>
			</TableScroll>
		</Panel>
		<Panel title={PAYLOAD_MESSAGE.RECONCILIATION} flush>
			<TableScroll>
				<table className={styles.table}>
					<thead>
						<tr>
							<th>{PAYLOAD_MESSAGE.EXCAVATOR}</th>
							<th className={styles.num}>{PAYLOAD_MESSAGE.PLANNED}</th>
							<th className={styles.num}>{PAYLOAD_MESSAGE.WEIGHED}</th>
							<th className={styles.num}>{PAYLOAD_MESSAGE.VS_PLAN}</th>
							<th className={styles.num}>{PAYLOAD_MESSAGE.FACTOR}</th>
						</tr>
					</thead>
					<tbody>
						{A.map(
							props.reconciliation,
							(row: TReconciliationRow): ReactElement => (
								<tr key={row.excavator_id}>
									<td className={styles.mono}>{row.excavator_id}</td>
									<td className={styles.num}>{formatNumber(row.planned_t)}</td>
									<td className={styles.num}>{formatNumber(row.weighed_t)}</td>
									<td className={styles.num}>{formatSignedPercent(row.variance_vs_plan_pct)}</td>
									<td className={styles.num}>{formatSignedPercent(row.factor_vs_weighed_pct)}</td>
								</tr>
							),
						)}
					</tbody>
				</table>
			</TableScroll>
		</Panel>
	</>
);
